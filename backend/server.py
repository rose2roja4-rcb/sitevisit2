"""
MANIFEST - Site Visit Management System
Main FastAPI Application Entry Point

This is a refactored modular structure:
- config.py: Configuration and environment variables
- database.py: MongoDB connection
- models/: Pydantic models organized by domain
- routers/: API route handlers organized by feature
- services/: Business logic and external service integrations
- utils/: Helper functions and utilities
"""

import logging
from datetime import datetime, timezone
from fastapi import FastAPI, APIRouter, Depends
from fastapi.staticfiles import StaticFiles
from starlette.middleware.cors import CORSMiddleware

from config import CORS_ORIGINS, UPLOAD_DIR
from database import close_db_connection
from services.auth_service import get_current_user
from routers import (
    auth_router,
    users_router,
    organizations_router,
    advance_requests_router,
    final_claims_router,
    photos_router,
    ai_router,
    dashboard_router
)

# Configure logging
logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create the main app
app = FastAPI(
    title="MANIFEST - Site Visit Management",
    description="AI-powered Site Visit Management System for real estate marketing",
    version="2.0.0"
)

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# ==================== ROOT ENDPOINTS ====================

@api_router.get("/")
async def root():
    """API root endpoint"""
    return {
        "message": "MANIFEST API - Site Visit Management System", 
        "version": "2.0.0"
    }

@api_router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy", 
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

@api_router.get("/auth/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    """Get current authenticated user"""
    return current_user

# ==================== INCLUDE ROUTERS ====================

# Authentication
api_router.include_router(auth_router)

# User management
api_router.include_router(users_router)

# Organization management (federations, rbos, rbus, project sites)
api_router.include_router(organizations_router)

# Advance requests workflow
api_router.include_router(advance_requests_router)

# Final claims workflow
api_router.include_router(final_claims_router)

# Photo uploads
api_router.include_router(photos_router)

# AI features (document extraction, team analysis)
api_router.include_router(ai_router)

# Dashboard statistics
api_router.include_router(dashboard_router)

# ==================== SETUP APP ====================

# Include the main API router
app.include_router(api_router)

# Mount uploads directory for serving static files
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== LIFECYCLE EVENTS ====================

@app.on_event("shutdown")
async def shutdown_event():
    """Clean up on shutdown"""
    await close_db_connection()
    logger.info("Application shutdown complete")

@app.on_event("startup")
async def startup_event():
    """Initialize on startup"""
    logger.info("MANIFEST API v2.0.0 started successfully")
    logger.info(f"Uploads directory: {UPLOAD_DIR}")
