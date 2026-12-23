from pydantic_settings import BaseSettings
from pydantic import Field, field_validator
from typing import List, Optional
import secrets
import os


class Settings(BaseSettings):
    PROJECT_NAME: str = "DSir"
    VERSION: str = "0.1.0"
    DESCRIPTION: str = "AI-powered adaptive learning platform for CBSE Commerce students"
    
    API_V1_STR: str = "/api/v1"
    
    DATABASE_URL: str = Field(
        default="postgresql://dsir:dsir@localhost:5432/dsir",
        description="PostgreSQL connection string"
    )
    
    REDIS_URL: str = Field(
        default="redis://localhost:6379/0",
        description="Redis connection string"
    )
    
    SECRET_KEY: Optional[str] = Field(
        default=None,
        description="Secret key for JWT tokens (required in production)"
    )
    
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7
    
    CORS_ORIGINS: List[str] = Field(
        default=["http://localhost:3000", "http://127.0.0.1:3000"],
        description="Allowed CORS origins"
    )
    
    # AI Provider Configuration
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    GOOGLE_API_KEY: Optional[str] = None
    
    DEFAULT_AI_PROVIDER: str = "openai"
    DEFAULT_MODEL: str = "gpt-4o-mini"
    
    # File Upload
    UPLOAD_DIR: str = "./uploads"
    MAX_FILE_SIZE: int = 50 * 1024 * 1024
    ALLOWED_FILE_TYPES: List[str] = Field(
        default=["application/pdf", "image/png", "image/jpeg", "image/gif", 
                 "application/msword", 
                 "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                 "application/vnd.openxmlformats-officedocument.presentationml.presentation",
                 "text/plain", "text/markdown"],
        description="Allowed MIME types for file uploads"
    )
    
    # Security
    RATE_LIMIT_REQUESTS: int = Field(default=100, description="Requests per minute per IP")
    RATE_LIMIT_WINDOW: int = Field(default=60, description="Rate limit window in seconds")
    AUTH_RATE_LIMIT_REQUESTS: int = Field(default=5, description="Auth requests per minute per IP")
    AUTH_RATE_LIMIT_WINDOW: int = Field(default=60, description="Auth rate limit window in seconds")
    
    # Demo Mode
    DEMO_MODE: bool = Field(default=False, description="Enable demo user creation")
    
    # Environment
    ENVIRONMENT: str = Field(default="development", description="Environment: development, staging, production")
    
    LOG_LEVEL: str = "INFO"
    
    # Security Headers
    SECURITY_HEADERS: bool = Field(default=True, description="Enable security headers middleware")
    
    @field_validator("SECRET_KEY")
    @classmethod
    def validate_secret_key(cls, v: str, info) -> str:
        if not v:
            env = os.getenv("ENVIRONMENT", "development")
            if env == "production":
                raise ValueError("SECRET_KEY is required in production environment")
            # Generate a random key for development
            return secrets.token_urlsafe(32)
        # Warn if using default/insecure key in production
        env = os.getenv("ENVIRONMENT", "development")
        if env == "production" and v in ("your-super-secret-key-change-in-production", "dev-secret-key"):
            raise ValueError("SECRET_KEY must not use default value in production")
        return v
    
    @field_validator("CORS_ORIGINS")
    @classmethod
    def validate_cors_origins(cls, v: List[str], info) -> List[str]:
        env = os.getenv("ENVIRONMENT", "development")
        if env == "production" and any(origin in ["http://localhost:3000", "http://127.0.0.1:3000"] for origin in v):
            raise ValueError("Production CORS origins cannot include localhost")
        return v
    
    @field_validator("ENVIRONMENT")
    @classmethod
    def validate_environment(cls, v: str) -> str:
        if v not in ["development", "staging", "production"]:
            raise ValueError("ENVIRONMENT must be one of: development, staging, production")
        return v
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()