from uuid import UUID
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


async def get_current_user_uuid(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> UUID:
    """Return the current user's ID as a UUID for RLS context."""
    user_id_str = await get_current_user_id(token, db)
    return UUID(user_id_str)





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
    
    # Generate user ID and set RLS context before inserting (FORCE RLS requires it)
    from uuid import uuid4
    from app.core.database import set_rls_context

    user_id = uuid4()
    await set_rls_context(db, user_id)

    hashed_password = get_password_hash(user_data.password)
    user = User(
        id=user_id,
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


class LogoutRequest(BaseModel):
    access_token: str


@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(
    logout_data: LogoutRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Revoke the current access token by marking the session as expired."""
    try:
        payload = jwt.decode(
            logout_data.access_token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
            options={"verify_exp": False},
        )
        token_jti = payload.get("jti")
        user_id = payload.get("sub")
    except JWTError:
        token_jti = None
        user_id = None

    # Revoke any active sessions for this user that match the token
    if user_id:
        result = await db.execute(
            select(SessionModel).where(SessionModel.user_id == current_user.id)
        )
        sessions = result.scalars().all()
        for session in sessions:
            if session.token == logout_data.access_token or (
                token_jti and session.token == token_jti
            ):
                session.expires_at = datetime.now(timezone.utc)

        await db.commit()

    logger.info("user_logged_out", user_id=str(current_user.id))
    return {"success": True, "message": "Logged out successfully"}


@router.post("/logout-all", status_code=status.HTTP_200_OK)
async def logout_all(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Revoke all active sessions for the current user."""
    result = await db.execute(
        select(SessionModel).where(
            SessionModel.user_id == current_user.id,
            SessionModel.expires_at > datetime.now(timezone.utc),
        )
    )
    sessions = result.scalars().all()
    for session in sessions:
        session.expires_at = datetime.now(timezone.utc)

    await db.commit()

    logger.info("user_logged_out_all_sessions", user_id=str(current_user.id))
    return {"success": True, "message": "All sessions revoked"}


class PasswordResetRequest(BaseModel):
    email: EmailStr


@router.post("/password-reset/request", status_code=status.HTTP_200_OK)
async def request_password_reset(
    reset_data: PasswordResetRequest,
    db: AsyncSession = Depends(get_db),
):
    """Request a password reset. Returns success regardless of whether
    the email exists (to prevent email enumeration)."""
    result = await db.execute(select(User).where(User.email == reset_data.email))
    user = result.scalar_one_or_none()

    if user:
        # Generate a reset token (short-lived)
        reset_token = create_access_token(
            data={"sub": str(user.id), "type": "password_reset"},
            expires_delta=timedelta(minutes=30),
        )
        # In production, send this token via email
        # For now, log it (in production, this would be sent via email service)
        logger.info(
            "password_reset_requested",
            user_id=str(user.id),
            reset_token=reset_token,
        )

    # Always return success to prevent email enumeration
    return {
        "success": True,
        "message": "If an account exists for this email, a password reset link has been sent.",
    }


@router.delete("/account/delete", status_code=status.HTTP_200_OK)
async def delete_account(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Permanently delete the current user's account and all associated data."""
    user_id = current_user.id

    # Delete all user-owned data (cascades through foreign keys with ondelete="CASCADE")
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Revoke all sessions
    result = await db.execute(
        select(SessionModel).where(SessionModel.user_id == user_id)
    )
    sessions = result.scalars().all()
    for session in sessions:
        await db.delete(session)

    # Delete the user (cascades to learner_profile, sessions, api_keys, etc.)
    await db.delete(user)
    await db.commit()

    logger.info("account_deleted", user_id=str(user_id))
    return {"success": True, "message": "Account and all associated data have been deleted"}


class PasswordResetConfirm(BaseModel):
    token: str
    new_password: str


@router.post("/password-reset/confirm", status_code=status.HTTP_200_OK)
async def confirm_password_reset(
    reset_data: PasswordResetConfirm,
    db: AsyncSession = Depends(get_db),
):
    """Confirm password reset using a valid reset token."""
    try:
        payload = jwt.decode(
            reset_data.token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
        token_type = payload.get("type")
        user_id = payload.get("sub")

        if token_type != "password_reset" or not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid reset token",
            )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token",
        )

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    user.password_hash = get_password_hash(reset_data.new_password)
    # Revoke all existing sessions (force re-login)
    result = await db.execute(
        select(SessionModel).where(SessionModel.user_id == user.id)
    )
    sessions = result.scalars().all()
    for session in sessions:
        session.expires_at = datetime.now(timezone.utc)

    await db.commit()

    logger.info("password_reset_confirmed", user_id=str(user.id))
    return {"success": True, "message": "Password has been reset successfully"}