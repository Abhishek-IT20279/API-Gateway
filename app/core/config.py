from pydantic_settings import BaseSettings
from typing import Dict, List

class Settings(BaseSettings):
    # App Settings
    APP_NAME: str = "Mini API Gateway"
    DEBUG: bool = True
    
    # Security
    API_KEY: str = "super-secret-key"  # In production, use environment variables
    
    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW: int = 60  # seconds
    # Algorithm: "fixed" or "sliding"
    RATE_LIMIT_ALGORITHM: str = "fixed"
    
    # Redis Settings
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    
    # Routing Configuration
    # Mapping path prefixes to target host URLs
    # Example: {"/users": "http://user-service:8000", "/orders": "http://order-service:8000"}
    ROUTES: Dict[str, str] = {
        "/httpbin": "http://127.0.0.1:80", # Using 127.0.0.1 for host networking compatibility
        "/mock": "http://localhost:8080"
    }

    class Config:
        env_file = ".env"

settings = Settings()
