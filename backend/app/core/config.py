from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List, Optional
import secrets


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
    
    SECRET_KEY: str = Field(
        default_factory=lambda: secrets.token_urlsafe(32),
        description="Secret key for JWT tokens"
    )
    
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7
    
    CORS_ORIGINS: List[str] = Field(
        default=["http://localhost:3000", "http://127.0.0.1:3000"],
        description="Allowed CORS origins"
    )
    
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    GOOGLE_API_KEY: Optional[str] = None
    
    DEFAULT_AI_PROVIDER: str = "openai"
    DEFAULT_MODEL: str = "gpt-4o-mini"
    
    UPLOAD_DIR: str = "./uploads"
    MAX_FILE_SIZE: int = 50 * 1024 * 1024
    
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()