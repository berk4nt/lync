"""
FastAPI main application for AI DevOps Co-Pilot
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.api import webhooks
from app.api import github_oauth
from app.utils.logger import setup_logging
from app.utils.error_handlers import register_error_handlers

# Setup enhanced logging
logger = setup_logging()

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description="Pre-Deployment Risk Analyzer for Regulated Enterprises",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register custom error handlers
register_error_handlers(app)


@app.on_event("startup")
async def startup_event():
    """Run on application startup"""
    from app.db import init_db
    from app.services.cache_service import get_cache_service
    
    logger.info(f"Starting {settings.APP_NAME} v{settings.VERSION}")
    logger.info(f"Debug mode: {settings.DEBUG}")
    logger.info(f"Mock services: {settings.USE_MOCK_SERVICES}")
    
    # Initialize database
    try:
        logger.info("Initializing database...")
        await init_db()
        logger.info("✅ Database initialized successfully")
    except Exception as e:
        logger.error(f"❌ Failed to initialize database: {e}", exc_info=True)
        if not settings.DEBUG:
            raise
    
    # Initialize cache service
    try:
        logger.info("Initializing cache service...")
        cache_service = get_cache_service()
        logger.info(f"✅ Cache service initialized (Redis: {cache_service.use_redis})")
    except Exception as e:
        logger.warning(f"⚠️ Cache service initialization warning: {e}")


@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown"""
    from app.services.cache_service import get_cache_service
    
    logger.info(f"Shutting down {settings.APP_NAME}")
    
    # Close cache connection
    try:
        cache_service = get_cache_service()
        await cache_service.close()
        logger.info("✅ Cache service closed")
    except Exception as e:
        logger.warning(f"⚠️ Error closing cache service: {e}")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "app": settings.APP_NAME,
        "version": settings.VERSION,
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.VERSION
    }


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": str(exc) if settings.DEBUG else "An error occurred"
        }
    )


# Include routers
app.include_router(webhooks.router, prefix="/webhook", tags=["webhooks"])
app.include_router(github_oauth.router, tags=["GitHub OAuth"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )

# Made with Bob
