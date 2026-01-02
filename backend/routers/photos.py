import uuid
import aiofiles
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Depends, UploadFile, File

from config import UPLOAD_DIR
from database import db
from models import SiteVisitPhoto, UserRole
from services.auth_service import get_current_user

router = APIRouter(prefix="/photos", tags=["Photos"])

@router.post("/upload")
async def upload_photo(
    claim_id: str,
    project_site_id: str,
    file: UploadFile = File(...),
    caption: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Upload a photo for a claim (Project Site Manager only)"""
    if current_user["role"] != UserRole.PROJECT_SITE_MANAGER:
        raise HTTPException(status_code=403, detail="Only Project Site Manager can upload photos")
    
    # Save file
    file_ext = file.filename.split(".")[-1] if file.filename else "jpg"
    file_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / f"{file_id}.{file_ext}"
    
    async with aiofiles.open(file_path, 'wb') as f:
        content = await file.read()
        await f.write(content)
    
    photo_url = f"/uploads/{file_id}.{file_ext}"
    
    photo = SiteVisitPhoto(
        claim_id=claim_id,
        project_site_id=project_site_id,
        uploaded_by=current_user["user_id"],
        photo_url=photo_url,
        caption=caption
    )
    
    photo_dict = photo.model_dump()
    photo_dict["uploaded_at"] = photo_dict["uploaded_at"].isoformat()
    
    await db.site_visit_photos.insert_one(photo_dict)
    
    # Update claim with photo
    await db.final_claims.update_one(
        {"id": claim_id},
        {"$push": {"photos": photo_url}}
    )
    
    photo_dict.pop("_id", None)
    return photo_dict

@router.get("/{claim_id}")
async def get_claim_photos(claim_id: str, current_user: dict = Depends(get_current_user)):
    """Get all photos for a claim"""
    photos = await db.site_visit_photos.find({"claim_id": claim_id}, {"_id": 0}).to_list(100)
    return photos
