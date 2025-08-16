from pydantic_settings import BaseSettings
from typing import List, Optional

class Settings(BaseSettings):
    # API Keys
    OPENAI_API_KEY: Optional[str] = None
    NEWSAPI_KEY: Optional[str] = None
    
    # Weaviate Configuration
    WEAVIATE_URL: str = "http://localhost:8080"
    WEAVIATE_API_KEY: Optional[str] = None
    
    # Application Settings
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"
    CORS_ORIGINS: List[str] = ["http://localhost:3000"]
    
    # GPT Settings
    GPT_MODEL: str = "gpt-4"
    GPT_TEMPERATURE: float = 0.1
    GPT_MAX_TOKENS: int = 1500
    
    # Rate Limiting
    REQUESTS_PER_MINUTE: int = 60
    BATCH_SIZE: int = 10
    
    class Config:
        env_file = ".env"

settings = Settings()
