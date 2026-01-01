import logging
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests

from config import GOOGLE_CLIENT_ID
from database import db
from models import GoogleAuthRequest, TokenResponse, User, UserRole
from services.auth_service import create_jwt_token

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/google", response_model=TokenResponse)
async def google_auth(request: GoogleAuthRequest):
    """Authenticate user with Google OAuth credential"""
    try:
        # Verify Google token
        idinfo = id_token.verify_oauth2_token(
            request.credential, 
            google_requests.Request(), 
            GOOGLE_CLIENT_ID
        )
        
        email = idinfo.get("email")
        name = idinfo.get("name", email.split("@")[0])
        picture = idinfo.get("picture", "")
        
        # Check if user exists
        existing_user = await db.users.find_one({"email": email}, {"_id": 0})
        
        if existing_user:
            # Update avatar if changed
            if picture and existing_user.get("avatar_url") != picture:
                await db.users.update_one(
                    {"id": existing_user["id"]},
                    {"$set": {"avatar_url": picture, "updated_at": datetime.now(timezone.utc).isoformat()}}
                )
                existing_user["avatar_url"] = picture
            
            token = create_jwt_token(existing_user)
            return TokenResponse(access_token=token, user=existing_user)
        
        # Create new user with default role
        new_user = User(
            email=email,
            name=name,
            role=UserRole.WEALTH_ADVISOR,
            avatar_url=picture
        )
        user_dict = new_user.model_dump()
        user_dict["created_at"] = user_dict["created_at"].isoformat()
        user_dict["updated_at"] = user_dict["updated_at"].isoformat()
        
        await db.users.insert_one(user_dict)
        
        # Remove MongoDB _id
        user_dict.pop("_id", None)
        
        token = create_jwt_token(user_dict)
        return TokenResponse(access_token=token, user=user_dict)
        
    except ValueError as e:
        logger.error(f"Google auth error: {e}")
        raise HTTPException(status_code=401, detail="Invalid Google token")

@router.get("/me")
async def get_me(current_user: dict = None):
    """Get current authenticated user"""
    from services.auth_service import get_current_user
    from fastapi import Depends
    # This endpoint needs to be called with the dependency injected from the main router
    return current_user
