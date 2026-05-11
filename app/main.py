from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.celery import CeleryIntegration

from app.core.config import Config
from app.core.logging import setup_logging, LoggingMiddleware
from app.database import init_db
import logging

# Setup logging first
setup_logging(log_level=Config.LOG_LEVEL, json_format=True)
logger = logging.getLogger(__name__)

# Initialize Sentry
if Config.SENTRY_DSN:
    sentry_sdk.init(
        dsn=Config.SENTRY_DSN,
        integrations=[FastApiIntegration(), CeleryIntegration()],
        traces_sample_rate=1.0
    )
    logger.info("Sentry initialized")

# Create FastAPI app (ONCE)
app = FastAPI(title=Config.APP_NAME, version=Config.APP_VERSION)

# Add logging middleware
app.add_middleware(LoggingMiddleware)

# Add CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create database tables
try:
    init_db()
    logger.info("Database tables created/verified")
except Exception as e:
    logger.error(f"Database initialization error: {e}")

# Import and include routers
from app.api import matches, expert_predictions

app.include_router(matches.router)
app.include_router(expert_predictions.router)

@app.get("/")
async def root():
    logger.info("Root endpoint accessed")
    return {"message": f"{Config.APP_NAME} v{Config.APP_VERSION}"}

@app.get("/health")
async def health():
    logger.debug("Health check performed")
    return {"status": "healthy"}

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")