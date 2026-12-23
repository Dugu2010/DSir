from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr
from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from passlib.context import CryptContext
import structlog
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.models.user import User, Session as SessionModel

router = APIRouter()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login")

logger = structlog.get_logger()


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class TokenData(BaseModel):
    user_id: str | None = None


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str


class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    avatar_url: str | None = None
    is_active: bool
    is_verified: bool
    created_at: datetime


class LearnerProfileCreate(BaseModel):
    board: str = "CBSE"
    current_class: int = 11
    academic_session: str
    stream: str = "COMMERCE"
    subjects: list[str] = []


class LearnerProfileResponse(BaseModel):
    id: str
    user_id: str
    name: str
    email: str
    board: str
    current_class: int
    academic_session: str
    stream: str
    subjects: list[str]
    preferences: dict
    onboarding_completed: bool
    created_at: datetime


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


async def get_current_user_id(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> str:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    # Verify user exists
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise credentials_exception
    return user_id


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise credentials_exception
    return user


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db),
):
    logger.info("user_registration_attempt", email=user_data.email)
    
    result = await db.execute(select(User).where(User.email == user_data.email))
    existing_user = result.scalar_one_or_none()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = get_password_hash(user_data.password)
    user = User(
        email=user_data.email,
        password_hash=hashed_password,
        name=user_data.name,
    )
    db.add(user)
    await db.flush()
    
    from app.models.learner import LearnerProfile
    learner_profile = LearnerProfile(
        user_id=user.id,
        name=user_data.name,
        email=user_data.email,
        board="CBSE",
        current_class=11,
        academic_session="2026-27",
        stream="COMMERCE",
        subjects=[],
        preferences={
            "theme": "system",
            "language": "en",
            "dailyStudyGoalMinutes": 180,
            "preferredStudyHours": {"start": "09:00", "end": "21:00"},
            "notifications": {
                "enabled": True,
                "studyReminders": True,
                "revisionDue": True,
                "examApproaching": True,
                "planUpdates": True,
                "achievements": True,
                "email": True,
                "push": False,
            },
            "aiTutor": {
                "personality": "friendly",
                "explanationDepth": "standard",
                "hintStyle": "progressive",
                "language": "en",
                "autoSuggestHints": True,
                "showConfidence": True,
            },
            "accessibility": {
                "reducedMotion": False,
                "highContrast": False,
                "largeText": False,
                "screenReaderOptimized": False,
                "keyboardNavigation": True,
            },
        },
    )
    db.add(learner_profile)
    await db.commit()
    await db.refresh(user)
    
    access_token = create_access_token(data={"sub": str(user.id)})
    
    logger.info("user_registered", user_id=str(user.id), learner_id=str(learner_profile.id))
    
    return Token(
        access_token=access_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
):
    logger.info("user_login_attempt", email=form_data.username)
    
    result = await db.execute(select(User).where(User.email == form_data.username))
    user = result.scalar_one_or_none()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Account is deactivated")
    
    user.last_login_at = datetime.now(timezone.utc)
    await db.commit()
    
    access_token = create_access_token(data={"sub": str(user.id)})
    
    logger.info("user_logged_in", user_id=str(user.id))
    
    return Token(
        access_token=access_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    return UserResponse(
        id=str(current_user.id),
        email=current_user.email,
        name=current_user.name,
        avatar_url=current_user.avatar_url,
        is_active=current_user.is_active,
        is_verified=current_user.is_verified,
        created_at=current_user.created_at,
    )


@router.post("/complete-onboarding", response_model=LearnerProfileResponse)
async def complete_onboarding(
    profile_data: LearnerProfileCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from app.models.learner import LearnerProfile
    
    result = await db.execute(select(LearnerProfile).where(LearnerProfile.user_id == current_user.id))
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")
    
    learner.board = profile_data.board
    learner.current_class = profile_data.current_class
    learner.academic_session = profile_data.academic_session
    learner.stream = profile_data.stream
    learner.subjects = profile_data.subjects
    learner.onboarding_completed = True
    learner.onboarding_completed_at = datetime.now(timezone.utc)
    
    await db.commit()
    await db.refresh(learner)
    
    logger.info("onboarding_completed", learner_id=str(learner.id))
    
    return LearnerProfileResponse(
        id=str(learner.id),
        user_id=str(learner.user_id),
        name=learner.name,
        email=learner.email,
        board=learner.board,
        current_class=learner.current_class,
        academic_session=learner.academic_session,
        stream=learner.stream,
        subjects=learner.subjects,
        preferences=learner.preferences,
        onboarding_completed=learner.onboarding_completed,
        created_at=learner.created_at,
    )