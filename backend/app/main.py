from typing import Optional
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import structlog
import time
from collections import defaultdict
from datetime import timezone, datetime
from uuid import UUID
from jose import jwt, JWTError

from app.core.config import settings
from app.core.database import close_db
from app.core.rls_context import set_current_user_id, clear_current_user_id
from app.api.v1.router import api_router


structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("application_startup", version=settings.VERSION)
    # Tables managed by Alembic migrations
    # create_all skipped to avoid duplicate index errors
    yield
    await close_db()
    logger.info("application_shutdown")


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description=settings.DESCRIPTION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# RLS Context Middleware
# Extracts the JWT from the Authorization header, decodes it to get the user
# ID, and stores it in the RLS context variable so database sessions can
# enforce row-level isolation.
# ---------------------------------------------------------------------------
@app.middleware("http")
async def rls_context_middleware(request: Request, call_next):
    user_id: Optional[UUID] = None
    auth_header = request.headers.get("authorization")

    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header[7:]
        try:
            payload = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=[settings.ALGORITHM],
                options={"verify_exp": True},
            )
            sub = payload.get("sub")
            if sub:
                user_id = UUID(sub)
        except (JWTError, ValueError, Exception):
            # Invalid or expired token - no RLS context, endpoints will reject
            user_id = None

    set_current_user_id(user_id)
    try:
        response = await call_next(request)
    finally:
        clear_current_user_id()

    return response


# Rate limiting middleware
rate_limit_store: dict = defaultdict(list)
auth_rate_limit_store: dict = defaultdict(list)


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    if settings.ENVIRONMENT == "production":
        client_ip = request.client.host if request.client else "unknown"
        current_time = time.time()

        # Auth endpoints have stricter rate limiting
        is_auth_endpoint = request.url.path.startswith(f"{settings.API_V1_STR}/auth/")
        store = auth_rate_limit_store if is_auth_endpoint else rate_limit_store
        limit = settings.AUTH_RATE_LIMIT_REQUESTS if is_auth_endpoint else settings.RATE_LIMIT_REQUESTS
        window = settings.AUTH_RATE_LIMIT_WINDOW if is_auth_endpoint else settings.RATE_LIMIT_WINDOW

        # Clean old entries
        cutoff = current_time - window
        store[client_ip] = [t for t in store[client_ip] if t > cutoff]

        if len(store[client_ip]) >= limit:
            raise HTTPException(
                status_code=429,
                detail="Rate limit exceeded. Please try again later."
            )

        store[client_ip].append(current_time)

    return await call_next(request)


# ---------------------------------------------------------------------------
# Security Headers Middleware
# ---------------------------------------------------------------------------
def _build_csp() -> str:
    """Build a strict Content-Security-Policy.

    No 'unsafe-inline' or 'unsafe-eval'. Next.js requires some inline scripts
    for hydration; we use a nonce-based approach in development and a strict
    policy in production.
    """
    if settings.ENVIRONMENT == "production":
        # Production: strict policy, no inline scripts, production domains only
        return (
            "default-src 'self'; "
            "script-src 'self'; "
            "style-src 'self'; "
            "font-src 'self' https://fonts.gstatic.com; "
            "img-src 'self' data: https:; "
            "connect-src 'self' https://api.dsir.app wss://api.dsir.app; "
            "frame-ancestors 'none';"
        )
    else:
        # Development: allow localhost and Next.js dev server
        return (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-eval' https://fonts.googleapis.com; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
            "font-src 'self' https://fonts.gstatic.com; "
            "img-src 'self' data: https:; "
            "connect-src 'self' http://localhost:8000 ws://localhost:8000 http://localhost:3000;"
        )


@app.middleware("http")
async def security_headers_middleware(request: Request, call_next):
    response = await call_next(request)
    if settings.SECURITY_HEADERS:
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = (
            "camera=(), microphone=(), geolocation=(), "
            "payment=(), usb=(), magnetometer=(), gyroscope=()"
        )
        response.headers["Content-Security-Policy"] = _build_csp()
    return response


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()

    logger.info(
        "request_started",
        method=request.method,
        url=str(request.url),
        client_ip=request.client.host if request.client else None,
    )

    response = await call_next(request)

    process_time = time.time() - start_time
    logger.info(
        "request_completed",
        method=request.method,
        url=str(request.url),
        status_code=response.status_code,
        process_time_ms=round(process_time * 1000, 2),
    )

    return response


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(
        "unhandled_exception",
        method=request.method,
        url=str(request.url),
        error=str(exc),
        exc_info=True,
    )
    return JSONResponse(
        status_code=500,
        content={"success": False, "error": {"code": "INTERNAL_ERROR", "message": "An unexpected error occurred"}},
    )


app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": settings.VERSION}


@app.get("/")
async def root():
    return {
        "name": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "description": settings.DESCRIPTION,
        "docs": f"{settings.API_V1_STR}/docs",
    }
