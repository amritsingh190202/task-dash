"""
Task-Dash Backend - FastAPI Application
Main entry point for the API server.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.core.config import settings
from app.db.database import init_db, close_db
from app.db.redis_cache import cache
from app.api import tasks_router, devices_router, weather_router, dashboard_router


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    Handles startup and shutdown events.
    """
    # Startup
    logger.info("Starting Task-Dash API...")
    
    # Initialize database
    try:
        await init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
    
    # Initialize Redis cache
    try:
        await cache.connect()
        logger.info("Redis cache connected successfully")
    except Exception as e:
        logger.warning(f"Redis connection failed (caching disabled): {e}")
    
    logger.info(f"Task-Dash API ready at http://localhost:8000{settings.API_PREFIX}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Task-Dash API...")
    await close_db()
    await cache.disconnect()
    logger.info("Cleanup complete")


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
    🚀 **Task-Dash API** - A productivity-oriented personal dashboard backend.
    
    ## Features
    
    * **Intelligent Task Management** - CRUD with smart priority scoring using NLP
    * **Device Monitoring** - Real-time network status with anomaly detection
    * **Weather Integration** - Current conditions with productivity correlation
    * **Unified Notifications** - Relevance-ranked notification feed
    * **Dashboard Layouts** - Customizable widget arrangement
    
    ## Data Science Features
    
    * Priority scoring algorithm using keyword extraction and deadline analysis
    * Statistical anomaly detection for network metrics (Z-score based)
    * Weather-productivity correlation analysis
    * GitHub-style productivity heatmaps
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(tasks_router, prefix=settings.API_PREFIX)
app.include_router(devices_router, prefix=settings.API_PREFIX)
app.include_router(weather_router, prefix=settings.API_PREFIX)
app.include_router(dashboard_router, prefix=settings.API_PREFIX)


# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint for monitoring."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION
    }


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information."""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "api_prefix": settings.API_PREFIX,
        "endpoints": {
            "tasks": f"{settings.API_PREFIX}/tasks",
            "devices": f"{settings.API_PREFIX}/devices",
            "weather": f"{settings.API_PREFIX}/weather",
            "dashboard": f"{settings.API_PREFIX}/dashboard"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
