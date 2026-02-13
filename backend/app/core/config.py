"""
Task-Dash Backend Configuration
"""
from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # Application
    APP_NAME: str = "Task-Dash API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    API_PREFIX: str = "/api/v1"
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://taskdash:taskdash@localhost:5432/taskdash"
    DATABASE_ECHO: bool = False
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    CACHE_TTL: int = 300  # 5 minutes
    
    # Security
    SECRET_KEY: str = "super-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # External APIs
    OPENWEATHER_API_KEY: Optional[str] = None
    GITHUB_TOKEN: Optional[str] = None
    
    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]
    
    # ML Model Settings
    PRIORITY_WEIGHT_DEADLINE: float = 0.35
    PRIORITY_WEIGHT_KEYWORDS: float = 0.25
    PRIORITY_WEIGHT_HISTORY: float = 0.20
    PRIORITY_WEIGHT_DEPENDENCIES: float = 0.20
    
    # Anomaly Detection Thresholds
    ANOMALY_STD_THRESHOLD: float = 2.5
    PING_SAMPLE_SIZE: int = 100
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Cached settings instance."""
    return Settings()


settings = get_settings()
