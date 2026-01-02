import httpx
import logging
from datetime import datetime, timezone, timedelta
from fastapi import HTTPException, Request, Response
from database import db

logger = logging.getLogger(__name__)

# Session configuration
SESSION_EXPIRY_DAYS = 7
EMERGENT_SESSION_API = "https://demobackend.emergentagent.com/auth/v1/env/oauth/session-data"

async def exchange_session_id(session_id: str) -> dict:
    """
    Exchange Emergent session_id for user data
    """
    async with httpx.AsyncClient() as client:
        try:
            logger.info(f"Exchanging session_id: {session_id[:20]}...")
            response = await client.get(
                EMERGENT_SESSION_API,
                headers={"X-Session-ID": session_id},
                timeout=10.0
            )
            logger.info(f"Emergent API response status: {response.status_code}")
            
            if response.status_code == 404:
                logger.error(f"Session ID not found or already used: {session_id[:20]}...")
                raise HTTPException(status_code=401, detail="Session ID not found or already used. Please try logging in again.")
            
            if response.status_code != 200:
                logger.error(f"Emergent API error: {response.status_code} - {response.text}")
                raise HTTPException(status_code=401, detail="Invalid session ID")
            
            data = response.json()
            logger.info(f"Successfully retrieved user data for: {data.get('email', 'unknown')}")
            return data
        except httpx.RequestError as e:
            logger.error(f"HTTP request error: {e}")
            raise HTTPException(status_code=500, detail=f"Auth service error: {str(e)}")

async def create_or_update_user(user_data: dict) -> dict:
    """
    Create new user or update existing user based on email
    Returns user document without MongoDB _id
    """
    import uuid
    from models.enums import UserRole
    
    email = user_data.get("email")
    name = user_data.get("name", email.split("@")[0] if email else "User")
    picture = user_data.get("picture", "")
    
    # Check if user exists by email
    existing_user = await db.users.find_one({"email": email}, {"_id": 0})
    
    if existing_user:
        # Update existing user if picture changed
        if picture and existing_user.get("picture") != picture:
            await db.users.update_one(
                {"user_id": existing_user["user_id"]},
                {"$set": {
                    "picture": picture,
                    "avatar_url": picture,
                    "updated_at": datetime.now(timezone.utc).isoformat()
                }}
            )
            existing_user["picture"] = picture
            existing_user["avatar_url"] = picture
        return existing_user
    
    # Create new user with default role (Wealth Advisor)
    new_user = {
        "user_id": f"user_{uuid.uuid4().hex[:12]}",
        "email": email,
        "name": name,
        "picture": picture,
        "avatar_url": picture,
        "role": UserRole.WEALTH_ADVISOR.value,
        "cadre": None,
        "phone": None,
        "federation_id": None,
        "rbo_id": None,
        "rbu_id": None,
        "status": "active",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.users.insert_one(new_user)
    # Remove MongoDB _id before returning
    new_user.pop("_id", None)
    return new_user

async def create_session(user_id: str, session_token: str) -> dict:
    """
    Create a new session in database
    """
    session_doc = {
        "user_id": user_id,
        "session_token": session_token,
        "expires_at": (datetime.now(timezone.utc) + timedelta(days=SESSION_EXPIRY_DAYS)).isoformat(),
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    # Delete any existing sessions for this user
    await db.user_sessions.delete_many({"user_id": user_id})
    
    # Insert new session
    await db.user_sessions.insert_one(session_doc)
    session_doc.pop("_id", None)
    return session_doc

async def get_current_user(request: Request) -> dict:
    """
    Get current authenticated user from session token
    Checks cookies first, then Authorization header as fallback
    """
    # Try to get session token from cookies first
    session_token = request.cookies.get("session_token")
    
    # Fallback to Authorization header
    if not session_token:
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            session_token = auth_header[7:]
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    # Find session in database
    session_doc = await db.user_sessions.find_one(
        {"session_token": session_token},
        {"_id": 0}
    )
    
    if not session_doc:
        raise HTTPException(status_code=401, detail="Invalid session")
    
    # Check session expiry with timezone awareness
    expires_at = session_doc["expires_at"]
    if isinstance(expires_at, str):
        expires_at = datetime.fromisoformat(expires_at)
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    
    if expires_at < datetime.now(timezone.utc):
        # Delete expired session
        await db.user_sessions.delete_one({"session_token": session_token})
        raise HTTPException(status_code=401, detail="Session expired")
    
    # Get user data
    user = await db.users.find_one(
        {"user_id": session_doc["user_id"]},
        {"_id": 0}
    )
    
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    return user

async def delete_session(session_token: str) -> bool:
    """
    Delete a session from database
    """
    result = await db.user_sessions.delete_one({"session_token": session_token})
    return result.deleted_count > 0

def set_session_cookie(response: Response, session_token: str):
    """
    Set httpOnly cookie with session token
    """
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        secure=True,
        samesite="none",
        path="/",
        max_age=SESSION_EXPIRY_DAYS * 24 * 60 * 60
    )

def clear_session_cookie(response: Response):
    """
    Clear session cookie
    """
    response.delete_cookie(
        key="session_token",
        path="/",
        httponly=True,
        secure=True,
        samesite="none"
    )
