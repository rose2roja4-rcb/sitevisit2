"""
Authentication Router - Emergent-managed Google OAuth
REMINDER: DO NOT HARDCODE THE URL, OR ADD ANY FALLBACKS OR REDIRECT URLS, THIS BREAKS THE AUTH
"""
import logging
from fastapi import APIRouter, HTTPException, Request, Response, Depends
from pydantic import BaseModel

from services.auth_service import (
    exchange_session_id,
    create_or_update_user,
    create_session,
    get_current_user,
    delete_session,
    set_session_cookie,
    clear_session_cookie
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["Authentication"])

class SessionRequest(BaseModel):
    session_id: str

@router.post("/session")
async def process_session(request: SessionRequest, response: Response):
    """
    Exchange Emergent session_id for user data and create session
    Called by frontend after Google OAuth redirect
    """
    try:
        # Exchange session_id with Emergent API
        session_data = await exchange_session_id(request.session_id)
        
        # Create or update user in database
        user = await create_or_update_user(session_data)
        
        # Create session in database
        session_token = session_data.get("session_token")
        if not session_token:
            raise HTTPException(status_code=500, detail="No session token received")
        
        await create_session(user["user_id"], session_token)
        
        # Set httpOnly cookie
        set_session_cookie(response, session_token)
        
        logger.info(f"User {user['email']} logged in successfully")
        
        return {
            "success": True,
            "user": user
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Session processing error: {e}")
        raise HTTPException(status_code=500, detail="Authentication failed")

@router.get("/me")
async def get_me(request: Request):
    """
    Get current authenticated user
    Validates session from cookie or Authorization header
    """
    user = await get_current_user(request)
    return user

@router.post("/logout")
async def logout(request: Request, response: Response):
    """
    Logout user - delete session and clear cookie
    """
    session_token = request.cookies.get("session_token")
    
    if not session_token:
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            session_token = auth_header[7:]
    
    if session_token:
        await delete_session(session_token)
    
    clear_session_cookie(response)
    
    return {"success": True, "message": "Logged out successfully"}

# Legacy endpoint for backward compatibility (will be deprecated)
@router.post("/google")
async def google_auth_legacy(request: Request):
    """
    Legacy Google OAuth endpoint - deprecated
    Use /auth/session with Emergent OAuth instead
    """
    raise HTTPException(
        status_code=410,
        detail="This endpoint is deprecated. Please use Emergent OAuth flow."
    )
