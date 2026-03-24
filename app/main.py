"""
FastAPI Application Entry Point.
This is the main server file that configures and runs the application.
"""
from fastapi import APIRouter, FastAPI
from app.core.config import get_settings
from app.routes import health, auth, products, orders

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="A simple Order Management System API for learning backend fundamentals",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

apiV1 = APIRouter(prefix="/api/v1")
apiV1.include_router(auth.router)
apiV1.include_router(products.router)
apiV1.include_router(orders.router)

app.include_router(health.router)
app.include_router(apiV1)

@app.get("/")
def root():
    """Root endpoint - API information."""
    return {
        "message": "Welcome to the Order Management System API",
        "docs": "/docs",
        "health": "/health",
        "api": "/api/v1"
    }
