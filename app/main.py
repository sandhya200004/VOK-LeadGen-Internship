"""
FastAPI main application entry point.

Initializes the application, configures middleware, and mounts routers.
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from config.config import settings
from app.database import init_db
from app.routers import auth, leads, users, scraper

# Lifespan context manager for startup/shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for application startup and shutdown.
    
    Initializes database on startup.
    """
    # Startup
    print("🚀 Starting Triverse Solutions LeadGen API...")
    print(f"📊 Environment: {settings.app.environment}")
    
    # Initialize database tables
    init_db()
    print("✅ Database initialized")
    
    yield
    
    # Shutdown
    print("👋 Shutting down Triverse Solutions LeadGen API...")


# Create FastAPI application
app = FastAPI(
    title=settings.app.app_name,
    version=settings.app.app_version,
    description="Lead generation platform by Triverse Solutions",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.app.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoint
@app.get("/health", tags=["Health"])
def health_check():
    """
    Health check endpoint.
    
    Returns:
        Status and version information
    """
    return {
        "status": "healthy",
        "app": settings.app.app_name,
        "version": settings.app.app_version,
        "environment": settings.app.environment
    }


# Root endpoint
@app.get("/", tags=["Root"])
def root():
    """
    Root endpoint with API information.
    
    Returns:
        Welcome message and documentation links
    """
    return {
        "message": "Welcome to Triverse Solutions LeadGen API",
        "version": settings.app.app_version,
        "docs": "/docs",
        "redoc": "/redoc"
    }


# Mount routers
app.include_router(auth.router)
app.include_router(leads.router)
app.include_router(users.router)
app.include_router(scraper.router)

# Email enrichment router
from app.enrichment.router import router as enrichment
app.include_router(enrichment)

# ICP qualification router
from app.routers.icp import router as icp
app.include_router(icp)


# Error handlers
@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    """Handle 404 errors."""
    return JSONResponse(
        status_code=404,
        content={
            "detail": "Resource not found",
            "path": str(request.url)
        }
    )


@app.exception_handler(500)
async def internal_error_handler(request: Request, exc):
    """Handle 500 errors."""
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "message": str(exc) if settings.app.debug else "An error occurred"
        }
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.app.debug
    )
