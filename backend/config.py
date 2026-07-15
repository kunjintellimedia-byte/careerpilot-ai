from pydantic_settings import BaseSettings
from functools import lru_cache
import os

class Settings(BaseSettings):
    app_name: str = "CareerPilot AI"
    app_version: str = "1.0.0"
    debug: bool = True
    
    # Database
    database_url: str = "sqlite:///./database/careerpilot.db"
    
    # JWT
    secret_key: str = "careerpilot-super-secret-key-change-in-production-2024"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440  # 24 hours
    
    # File Upload
    upload_dir: str = "./uploads"
    max_file_size: int = 10_485_760  # 10MB
    
    # Datasets
    datasets_dir: str = "../datasets"
    
    # CORS
    cors_origins: list = [
        "http://localhost:5173",
        "http://localhost:3000",
        "https://careerpilot-ai.vercel.app"
    ]

    class Config:
        env_file = ".env"

@lru_cache()
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
