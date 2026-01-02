from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Depends

from database import db
from models import UserCreate, User, UserRole
from services.auth_service import get_current_user

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("", response_model=List[Dict[str, Any]])
async def get_users(
    current_user: dict = Depends(get_current_user),
    federation_id: Optional[str] = None,
    rbo_id: Optional[str] = None,
    role: Optional[str] = None
):
    """Get all users with optional filters"""
    if current_user["role"] not in [UserRole.SYSTEM_ADMIN, UserRole.CEO, UserRole.MARKETING_HEAD, 
                                     UserRole.FEDERATION_PRESIDENT, UserRole.RBO_HEAD]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    query = {}
    if federation_id:
        query["federation_id"] = federation_id
    if rbo_id:
        query["rbo_id"] = rbo_id
    if role:
        query["role"] = role
    
    users = await db.users.find(query, {"_id": 0}).to_list(1000)
    return users

@router.post("", response_model=Dict[str, Any])
async def create_user(user_data: UserCreate, current_user: dict = Depends(get_current_user)):
    """Create a new user (System Admin only)"""
    if current_user["role"] != UserRole.SYSTEM_ADMIN:
        raise HTTPException(status_code=403, detail="Only System Admin can create users")
    
    existing = await db.users.find_one({"email": user_data.email})
    if existing:
        raise HTTPException(status_code=400, detail="User with this email already exists")
    
    new_user = User(**user_data.model_dump())
    user_dict = new_user.model_dump()
    user_dict["created_at"] = user_dict["created_at"].isoformat()
    user_dict["updated_at"] = user_dict["updated_at"].isoformat()
    
    await db.users.insert_one(user_dict)
    user_dict.pop("_id", None)
    return user_dict

@router.put("/{user_id}", response_model=Dict[str, Any])
async def update_user(user_id: str, user_data: UserCreate, current_user: dict = Depends(get_current_user)):
    """Update an existing user (System Admin only)"""
    if current_user["role"] != UserRole.SYSTEM_ADMIN:
        raise HTTPException(status_code=403, detail="Only System Admin can update users")
    
    update_dict = user_data.model_dump()
    update_dict["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    result = await db.users.update_one({"user_id": user_id}, {"$set": update_dict})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="User not found")
    
    updated = await db.users.find_one({"user_id": user_id}, {"_id": 0})
    return updated
