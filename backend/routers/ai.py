import os
import uuid
import json
import logging
import aiofiles
from typing import Optional
from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Query

from config import UPLOAD_DIR, EMERGENT_LLM_KEY
from database import db
from models import AIAnalysisRequest, AIAnalysisLog, UserRole, AdvanceStatus, ClaimStatus
from services.auth_service import get_current_user
from services.ai_service import extract_document_data, analyze_team_performance

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ai", tags=["AI"])

@router.post("/extract-document")
async def extract_document(
    file: UploadFile = File(...),
    form_type: str = Query(..., description="advance or claim"),
    current_user: dict = Depends(get_current_user)
):
    """Extract data from uploaded document using AI"""
    try:
        # Save uploaded file temporarily
        file_ext = file.filename.split(".")[-1] if file.filename else "jpg"
        temp_path = UPLOAD_DIR / f"temp_{uuid.uuid4()}.{file_ext}"
        
        async with aiofiles.open(temp_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # Determine mime type
        mime_map = {
            "jpg": "image/jpeg",
            "jpeg": "image/jpeg",
            "png": "image/png",
            "pdf": "application/pdf"
        }
        mime_type = mime_map.get(file_ext.lower(), "image/jpeg")
        
        # Call AI service
        result = await extract_document_data(str(temp_path), mime_type, form_type)
        
        # Clean up temp file
        os.remove(temp_path)
        
        # Parse JSON from response
        response_text = result["raw_response"].strip()
        if response_text.startswith("```"):
            response_text = response_text.split("```")[1]
            if response_text.startswith("json"):
                response_text = response_text[4:]
        
        extracted_data = json.loads(response_text)
        
        return {"extracted_data": extracted_data, "raw_response": result["raw_response"]}
        
    except Exception as e:
        logger.error(f"Document extraction error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to extract document data: {str(e)}")

@router.post("/analyze-team")
async def analyze_team(request: AIAnalysisRequest, current_user: dict = Depends(get_current_user)):
    """Analyze team performance using AI"""
    if current_user["role"] not in [UserRole.CEO, UserRole.MARKETING_HEAD, UserRole.FEDERATION_PRESIDENT, 
                                     UserRole.FINANCE_HEAD, UserRole.RBO_HEAD]:
        raise HTTPException(status_code=403, detail="Not authorized to view AI analysis")
    
    try:
        # Build query based on scope
        query = {}
        if request.scope == "federation":
            query["federation_id"] = request.scope_id
        elif request.scope == "rbo":
            query["rbo_id"] = request.scope_id
        elif request.scope == "rbu":
            query["rbu_id"] = request.scope_id
        
        # Get advance requests in date range
        advances = await db.advance_requests.find(
            {**query, "status": {"$in": [AdvanceStatus.PAID, AdvanceStatus.APPROVED]}},
            {"_id": 0}
        ).to_list(1000)
        
        # Get final claims in date range
        claims = await db.final_claims.find(
            {**query, "status": {"$in": [ClaimStatus.PAID, ClaimStatus.APPROVED]}},
            {"_id": 0}
        ).to_list(1000)
        
        # Get users for the scope
        users = await db.users.find(query, {"_id": 0, "id": 1, "name": 1, "role": 1}).to_list(1000)
        
        # Prepare summary data
        total_advances = len(advances)
        total_claims = len(claims)
        total_advance_amount = sum(a.get("advance_amount", 0) for a in advances)
        total_claim_amount = sum(c.get("total_claim_amount", 0) for c in claims)
        
        # Users with activity
        active_user_ids = set([a.get("requester_id") for a in advances] + [c.get("claimant_id") for c in claims])
        inactive_users = [u for u in users if u["id"] not in active_user_ids]
        
        # Prepare analysis data
        analysis_data = {
            "start_date": request.start_date,
            "end_date": request.end_date,
            "scope": request.scope,
            "total_advances": total_advances,
            "total_claims": total_claims,
            "total_advance_amount": total_advance_amount,
            "total_claim_amount": total_claim_amount,
            "total_users": len(users),
            "active_users": len(active_user_ids),
            "inactive_users": len(inactive_users),
            "inactive_user_names": [u['name'] + ' (' + u['role'] + ')' for u in inactive_users[:10]]
        }
        
        # Call AI service
        result = await analyze_team_performance(analysis_data, current_user["user_id"])
        
        # Save analysis log
        log = AIAnalysisLog(
            run_by_user_id=current_user["user_id"],
            scope=request.scope,
            input_parameters={
                "start_date": request.start_date,
                "end_date": request.end_date,
                "scope_id": request.scope_id
            },
            raw_reasoning=result["analysis"],
            summarized_insights=result["analysis"],
            suggestions=""
        )
        
        log_dict = log.model_dump()
        log_dict["run_datetime"] = log_dict["run_datetime"].isoformat()
        await db.ai_analysis_logs.insert_one(log_dict)
        
        return {
            "analysis": result["analysis"],
            "summary": {
                "total_advances": total_advances,
                "total_claims": total_claims,
                "total_advance_amount": total_advance_amount,
                "total_claim_amount": total_claim_amount,
                "active_users": len(active_user_ids),
                "inactive_users": len(inactive_users)
            }
        }
        
    except Exception as e:
        logger.error(f"AI analysis error: {e}")
        raise HTTPException(status_code=500, detail=f"AI analysis failed: {str(e)}")
