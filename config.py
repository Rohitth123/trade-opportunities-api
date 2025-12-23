import os
from typing import Optional

class Config:
    """Application configuration"""
    
    # API Configuration
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    TOKEN_EXPIRE_MINUTES: int = int(os.getenv("TOKEN_EXPIRE_MINUTES", "1440"))
    
    # Gemini Configuration
    GEMINI_API_KEY: Optional[str] = os.getenv("GEMINI_API_KEY")
    GEMINI_MODEL: str = "gemini-1.5-flash"
    
    # Server Configuration
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # Rate Limiting
    RATE_LIMIT_GUEST: tuple = (5, 60)      # 5 requests per 60 minutes
    RATE_LIMIT_AUTH: tuple = (20, 60)      # 20 requests per 60 minutes
    
    # Search Configuration
    SEARCH_TIMEOUT: int = 10
    SEARCH_RESULTS_COUNT: int = 5

config = Config()
