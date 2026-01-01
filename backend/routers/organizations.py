from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Depends

from database import db
from models import (
    FederationBase, Federation, 
    RBOBase, RBO, 
    RBUBase, RBU,
    ProjectSiteBase, ProjectSite,
    UserRole
)
from services.auth_service import get_current_user

router = APIRouter(tags=["Organizations"])

# ==================== FEDERATIONS ====================

@router.get("/federations", response_model=List[Dict[str, Any]])
async def get_federations(current_user: dict = Depends(get_current_user)):
    """Get all federations"""
    federations = await db.federations.find({}, {"_id": 0}).to_list(100)
    return federations

@router.post("/federations", response_model=Dict[str, Any])
async def create_federation(data: FederationBase, current_user: dict = Depends(get_current_user)):
    """Create a new federation (System Admin only)"""
    if current_user["role"] != UserRole.SYSTEM_ADMIN:
        raise HTTPException(status_code=403, detail="Only System Admin can create federations")
    
    federation = Federation(**data.model_dump())
    fed_dict = federation.model_dump()
    fed_dict["created_at"] = fed_dict["created_at"].isoformat()
    await db.federations.insert_one(fed_dict)
    fed_dict.pop("_id", None)
    return fed_dict

@router.put("/federations/{fed_id}", response_model=Dict[str, Any])
async def update_federation(fed_id: str, data: FederationBase, current_user: dict = Depends(get_current_user)):
    """Update a federation (System Admin only)"""
    if current_user["role"] != UserRole.SYSTEM_ADMIN:
        raise HTTPException(status_code=403, detail="Only System Admin can update federations")
    
    result = await db.federations.update_one({"id": fed_id}, {"$set": data.model_dump()})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Federation not found")
    
    updated = await db.federations.find_one({"id": fed_id}, {"_id": 0})
    return updated

# ==================== RBOs ====================

@router.get("/rbos", response_model=List[Dict[str, Any]])
async def get_rbos(current_user: dict = Depends(get_current_user), federation_id: Optional[str] = None):
    """Get all RBOs with optional federation filter"""
    query = {}
    if federation_id:
        query["federation_id"] = federation_id
    rbos = await db.rbos.find(query, {"_id": 0}).to_list(100)
    return rbos

@router.post("/rbos", response_model=Dict[str, Any])
async def create_rbo(data: RBOBase, current_user: dict = Depends(get_current_user)):
    """Create a new RBO (System Admin only)"""
    if current_user["role"] != UserRole.SYSTEM_ADMIN:
        raise HTTPException(status_code=403, detail="Only System Admin can create RBOs")
    
    rbo = RBO(**data.model_dump())
    rbo_dict = rbo.model_dump()
    rbo_dict["created_at"] = rbo_dict["created_at"].isoformat()
    await db.rbos.insert_one(rbo_dict)
    rbo_dict.pop("_id", None)
    return rbo_dict

@router.put("/rbos/{rbo_id}", response_model=Dict[str, Any])
async def update_rbo(rbo_id: str, data: RBOBase, current_user: dict = Depends(get_current_user)):
    """Update an RBO (System Admin only)"""
    if current_user["role"] != UserRole.SYSTEM_ADMIN:
        raise HTTPException(status_code=403, detail="Only System Admin can update RBOs")
    
    result = await db.rbos.update_one({"id": rbo_id}, {"$set": data.model_dump()})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="RBO not found")
    
    updated = await db.rbos.find_one({"id": rbo_id}, {"_id": 0})
    return updated

# ==================== RBUs ====================

@router.get("/rbus", response_model=List[Dict[str, Any]])
async def get_rbus(current_user: dict = Depends(get_current_user), rbo_id: Optional[str] = None):
    """Get all RBUs with optional RBO filter"""
    query = {}
    if rbo_id:
        query["rbo_id"] = rbo_id
    rbus = await db.rbus.find(query, {"_id": 0}).to_list(100)
    return rbus

@router.post("/rbus", response_model=Dict[str, Any])
async def create_rbu(data: RBUBase, current_user: dict = Depends(get_current_user)):
    """Create a new RBU (System Admin only)"""
    if current_user["role"] != UserRole.SYSTEM_ADMIN:
        raise HTTPException(status_code=403, detail="Only System Admin can create RBUs")
    
    rbu = RBU(**data.model_dump())
    rbu_dict = rbu.model_dump()
    rbu_dict["created_at"] = rbu_dict["created_at"].isoformat()
    await db.rbus.insert_one(rbu_dict)
    rbu_dict.pop("_id", None)
    return rbu_dict

# ==================== PROJECT SITES ====================

@router.get("/project-sites", response_model=List[Dict[str, Any]])
async def get_project_sites(current_user: dict = Depends(get_current_user), federation_id: Optional[str] = None):
    """Get all project sites with optional federation filter"""
    query = {}
    if federation_id:
        query["federation_id"] = federation_id
    sites = await db.project_sites.find(query, {"_id": 0}).to_list(100)
    return sites

@router.post("/project-sites", response_model=Dict[str, Any])
async def create_project_site(data: ProjectSiteBase, current_user: dict = Depends(get_current_user)):
    """Create a new project site (System Admin only)"""
    if current_user["role"] != UserRole.SYSTEM_ADMIN:
        raise HTTPException(status_code=403, detail="Only System Admin can create project sites")
    
    site = ProjectSite(**data.model_dump())
    site_dict = site.model_dump()
    site_dict["created_at"] = site_dict["created_at"].isoformat()
    await db.project_sites.insert_one(site_dict)
    site_dict.pop("_id", None)
    return site_dict
