import uuid
from datetime import datetime, timezone
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from models.enums import UserRole, EntityStatus

class UserBase(BaseModel):
    email: EmailStr
    name: str
    role: UserRole
    cadre: Optional[str] = None
    phone: Optional[str] = None
    federation_id: Optional[str] = None
    rbo_id: Optional[str] = None
    rbu_id: Optional[str] = None
    status: EntityStatus = EntityStatus.ACTIVE

class UserCreate(UserBase):
    pass

class User(UserBase):
    model_config = ConfigDict(extra="ignore")
    user_id: str = Field(default_factory=lambda: f"user_{uuid.uuid4().hex[:12]}")
    avatar_url: Optional[str] = None
    picture: Optional[str] = None  # From Google OAuth
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Session model for Emergent Auth
class UserSession(BaseModel):
    user_id: str
    session_token: str
    expires_at: datetime
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Legacy models for backward compatibility
class GoogleAuthRequest(BaseModel):
    credential: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]
