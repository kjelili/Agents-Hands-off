from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # App
    APP_NAME: str = "Agent Handoff Protocol"
    APP_VERSION: str = "0.1.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Database
    DATABASE_URL: str
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    # Frustration Scoring
    FRUSTRATION_THRESHOLD_WATCH: int = 50
    FRUSTRATION_THRESHOLD_WARNING: int = 70
    FRUSTRATION_THRESHOLD_HANDOFF: int = 80
    FRUSTRATION_VELOCITY_THRESHOLD: int = 20  # Points increase in 2 turns
    
    # Handoff
    HANDOFF_CARD_MAX_LENGTH: int = 500
    HANDOFF_SUGGESTED_OPENING_MAX_LENGTH: int = 200
    
    # API
    API_V1_PREFIX: str = "/api/v1"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
