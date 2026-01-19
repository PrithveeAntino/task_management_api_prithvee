from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "Task Management API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Database - defaults to sqlite for development if not provided
    DATABASE_URL: str = "sqlite:///./tasks.db"
    
    # Security - These MUST be provided via environment variables in production
    SECRET_KEY: str 
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # Rate Limiting
    RATE_LIMIT_PER_15_MIN: int = 100

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True)

settings = Settings()
