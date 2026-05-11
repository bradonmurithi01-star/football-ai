#!/usr/bin/env python
"""Initialize the database - create tables and test connection"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import init_db, engine
from app.core.config import Config
from app.core.logging import setup_logging
from sqlalchemy import text
import logging

setup_logging()
logger = logging.getLogger(__name__)

def test_connection():
    """Test database connection"""
    try:
        with engine.connect() as conn:
            # Use text() for SQLAlchemy 2.0+
            result = conn.execute(text("SELECT 1"))
            result.fetchone()
            logger.info("Database connection successful!")
            return True
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        return False

def main():
    """Initialize database"""
    logger.info("Initializing database...")
    
    # Validate config
    if not Config.validate():
        logger.error("Configuration validation failed")
        sys.exit(1)
    
    # Test connection
    if not test_connection():
        logger.error("Cannot connect to database. Please check your DATABASE_URL")
        sys.exit(1)
    
    # Create tables
    try:
        init_db()
        logger.info("Database initialization completed successfully!")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()