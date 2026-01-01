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
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    avatar_url: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class GoogleAuthRequest(BaseModel):
    credential: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]
