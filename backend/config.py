"""
Stock Analyst Backend Configuration
"""
from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    # App
    app_name: str = "Stock Analyst"
    debug: bool = True
    
    # Database
    database_url: str = "sqlite+aiosqlite:///./data/stock_analyst.db"
    
    # Google AI
    google_api_key: Optional[str] = None
    default_model: str = "gemini-2.0-flash"
    
    # Data refresh
    refresh_interval_minutes: int = 5
    cache_ttl_seconds: int = 3600
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
