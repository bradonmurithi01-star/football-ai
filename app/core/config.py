import os
from dotenv import load_dotenv
import logging

logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

class Config:
    # Database - default to PostgreSQL
    DATABASE_URL = os.getenv(
        "DATABASE_URL", 
        "postgresql://postgres:postgres@localhost:5432/football_ai"
    )
    
    # Redis
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    
    # API Keys
    RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")
    SPORTMONKS_KEY = os.getenv("SPORTMONKS_KEY")
    WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")
    
    # MCP Server URLs
    MCP_APIFOOTBALL_URL = os.getenv("MCP_APIFOOTBALL_URL", "http://localhost:8001")
    MCP_SPORTMONKS_URL = os.getenv("MCP_SPORTMONKS_URL", "http://localhost:8002")
    MCP_WEATHER_URL = os.getenv("MCP_WEATHER_URL", "http://localhost:8003")
    
    # Sentry
    SENTRY_DSN = os.getenv("SENTRY_DSN")
    
    # Celery
    CELERY_BROKER_URL = REDIS_URL
    CELERY_RESULT_BACKEND = REDIS_URL
    
    # App
    APP_NAME = "Football AI Predictor"
    APP_VERSION = "1.0.0"
    
    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    
    @classmethod
    def validate(cls):
        """Validate required configuration"""
        required = ['RAPIDAPI_KEY']
        missing = [key for key in required if not getattr(cls, key)]
        if missing:
            logger.warning(f"Missing required environment variables: {missing}")
            return False
        return True