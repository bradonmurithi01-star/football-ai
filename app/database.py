from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import Config
import logging
import time

logger = logging.getLogger(__name__)

def create_db_engine(max_retries=5):
    """Create database engine with retry logic"""
    for attempt in range(max_retries):
        try:
            # For SQLite
            if "sqlite" in Config.DATABASE_URL:
                engine = create_engine(
                    Config.DATABASE_URL,
                    connect_args={"check_same_thread": False},
                    echo=False
                )
            # For PostgreSQL
            else:
                engine = create_engine(
                    Config.DATABASE_URL,
                    pool_pre_ping=True,
                    pool_size=5,
                    max_overflow=10,
                    echo=False
                )
            
            # Test connection
            with engine.connect() as conn:
                if "sqlite" in Config.DATABASE_URL:
                    conn.execute(text("SELECT 1"))
                else:
                    conn.execute(text("SELECT 1"))
            
            logger.info(f"Database connection established successfully")
            return engine
            
        except Exception as e:
            logger.warning(f"Database connection attempt {attempt + 1} failed: {e}")
            if attempt < max_retries - 1:
                time.sleep(3)
            else:
                logger.error(f"Failed to connect to database after {max_retries} attempts")
                # For development, you might want to use SQLite as fallback
                logger.info("Attempting to use SQLite as fallback...")
                try:
                    fallback_url = "sqlite:///./football_ai_fallback.db"
                    engine = create_engine(fallback_url, connect_args={"check_same_thread": False})
                    with engine.connect() as conn:
                        conn.execute(text("SELECT 1"))
                    logger.info(f"Using SQLite fallback database at {fallback_url}")
                    return engine
                except:
                    raise
    
    return None

# Create engine
engine = create_db_engine()

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()

def get_db():
    """Dependency for FastAPI to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Initialize database - create all tables"""
    try:
        # Import all models here to ensure they're registered
        from app import models
        
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
        
        # Verify tables were created
        if "sqlite" in str(engine.url):
            with engine.connect() as conn:
                result = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
                tables = [row[0] for row in result]
                logger.info(f"Created tables: {tables}")
        else:
            with engine.connect() as conn:
                result = conn.execute(text("SELECT tablename FROM pg_tables WHERE schemaname='public';"))
                tables = [row[0] for row in result]
                logger.info(f"Created tables: {tables}")
        
    except Exception as e:
        logger.error(f"Failed to create database tables: {e}")
        raise