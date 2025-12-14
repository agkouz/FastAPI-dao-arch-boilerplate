from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings using Pydantic Settings"""
    
    # Application
    app_name: str = "FastAPI Example"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Database
    database_url: str = "sqlite:///./app.db"
    
    # Security
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Business rules
    max_order_quantity: int = 1000
    min_order_value: float = 1.0
    
    # Pagination
    default_page_size: int = 100
    max_page_size: int = 1000

    class Config:
        env_file = ".env"
        case_sensitive = False


# Create settings instance
settings = Settings()
