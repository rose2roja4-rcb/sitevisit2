import uuid
from datetime import datetime, timezone
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from models.enums import EntityStatus

class FederationBase(BaseModel):
    name: str
    description: Optional[str] = None

class Federation(FederationBase):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    status: EntityStatus = EntityStatus.ACTIVE
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class RBOBase(BaseModel):
    name: str
    federation_id: str
    head_user_id: Optional[str] = None
    description: Optional[str] = None

class RBO(RBOBase):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    status: EntityStatus = EntityStatus.ACTIVE
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class RBUBase(BaseModel):
    name: str
    rbo_id: str
    owner_user_id: Optional[str] = None
    description: Optional[str] = None

class RBU(RBUBase):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    status: EntityStatus = EntityStatus.ACTIVE
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ProjectSiteBase(BaseModel):
    name: str
    federation_id: str
    location: str
    site_manager_id: Optional[str] = None
    description: Optional[str] = None

class ProjectSite(ProjectSiteBase):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    status: EntityStatus = EntityStatus.ACTIVE
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
