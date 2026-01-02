from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Depends

from database import db
from models import FinalClaimBase, FinalClaim, ClaimStatus, AdvanceStatus, UserRole, ApprovalAction, PaymentAction
from services.auth_service import get_current_user
from utils.helpers import generate_reference_no, get_user_hierarchy

router = APIRouter(prefix="/final-claims", tags=["Final Claims"])

@router.get("", response_model=List[Dict[str, Any]])
async def get_final_claims(
    current_user: dict = Depends(get_current_user),
    status: Optional[str] = None,
    my_claims: bool = False,
    pending_verification: bool = False,
    pending_approval: bool = False,
    pending_payment: bool = False
):
    """Get final claims with filters based on user role"""
    query = {}
    role = current_user["role"]
    
    if my_claims:
        query["claimant_id"] = current_user["user_id"]
    elif pending_verification:
        if role == UserRole.PROJECT_SITE_MANAGER:
            query["status"] = ClaimStatus.SUBMITTED
        elif role == UserRole.SITE_MGMT_HEAD:
            query["federation_id"] = current_user.get("federation_id")
            query["status"] = ClaimStatus.SUBMITTED
    elif pending_approval:
        if role == UserRole.SITE_MGMT_HEAD:
            query["federation_id"] = current_user.get("federation_id")
            query["status"] = ClaimStatus.VERIFIED
    elif pending_payment:
        if role in [UserRole.FINANCE_EXEC, UserRole.FINANCE_HEAD]:
            query["federation_id"] = current_user.get("federation_id")
            query["status"] = ClaimStatus.APPROVED
    else:
        if role not in [UserRole.CEO, UserRole.MARKETING_HEAD, UserRole.SYSTEM_ADMIN]:
            if role == UserRole.FEDERATION_PRESIDENT:
                query["federation_id"] = current_user.get("federation_id")
            elif role in [UserRole.RBO_HEAD, UserRole.RBO_DEPUTY]:
                query["rbo_id"] = current_user.get("rbo_id")
            elif current_user.get("rbu_id"):
                query["rbu_id"] = current_user.get("rbu_id")
    
    if status:
        query["status"] = status
    
    claims = await db.final_claims.find(query, {"_id": 0}).sort("created_at", -1).to_list(500)
    
    # Enrich with claimant name
    for claim in claims:
        claimant = await db.users.find_one({"user_id": claim.get("claimant_id")}, {"_id": 0, "name": 1})
        claim["claimant_name"] = claimant.get("name") if claimant else "Unknown"
    
    return claims

@router.post("", response_model=Dict[str, Any])
async def create_final_claim(data: FinalClaimBase, current_user: dict = Depends(get_current_user)):
    """Create a new final claim"""
    hierarchy = await get_user_hierarchy(current_user)
    
    total_expenses = data.expense_petrol + data.expense_maintenance + data.expense_hired_vehicle + data.expense_pocket
    
    # Get advance received if linked
    advance_received = 0
    if data.linked_advance_id:
        advance = await db.advance_requests.find_one({"id": data.linked_advance_id}, {"_id": 0})
        if advance and advance.get("status") == AdvanceStatus.PAID:
            advance_received = advance.get("advance_amount", 0)
    
    net_claim = total_expenses - advance_received
    
    claim = FinalClaim(
        **data.model_dump(),
        reference_no=generate_reference_no("CLM"),
        claimant_id=current_user["user_id"],
        federation_id=hierarchy.get("federation_id", ""),
        rbo_id=hierarchy.get("rbo_id", ""),
        rbu_id=hierarchy.get("rbu_id"),
        total_claim_amount=total_expenses,
        advance_received=advance_received,
        net_claim_amount=net_claim,
        status=ClaimStatus.DRAFT
    )
    
    claim_dict = claim.model_dump()
    claim_dict["created_at"] = claim_dict["created_at"].isoformat()
    claim_dict["updated_at"] = claim_dict["updated_at"].isoformat()
    
    await db.final_claims.insert_one(claim_dict)
    claim_dict.pop("_id", None)
    return claim_dict

@router.post("/{claim_id}/submit")
async def submit_final_claim(claim_id: str, current_user: dict = Depends(get_current_user)):
    """Submit a final claim for verification"""
    existing = await db.final_claims.find_one({"id": claim_id}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Claim not found")
    
    if existing["claimant_id"] != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    await db.final_claims.update_one(
        {"id": claim_id},
        {"$set": {"status": ClaimStatus.SUBMITTED, "updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    return {"message": "Claim submitted successfully"}

@router.post("/{claim_id}/verify")
async def verify_final_claim(claim_id: str, action: ApprovalAction, current_user: dict = Depends(get_current_user)):
    """Verify a final claim (Site Management Head only)"""
    if current_user["role"] != UserRole.SITE_MGMT_HEAD:
        raise HTTPException(status_code=403, detail="Only Site Management Head can verify")
    
    existing = await db.final_claims.find_one({"id": claim_id}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Claim not found")
    
    new_status = ClaimStatus.VERIFIED if action.action == "approve" else ClaimStatus.REJECTED
    
    await db.final_claims.update_one(
        {"id": claim_id},
        {"$set": {
            "status": new_status,
            "verifier_id": current_user["user_id"],
            "verification_date": datetime.now(timezone.utc).isoformat(),
            "verification_remarks": action.remarks,
            "updated_at": datetime.now(timezone.utc).isoformat()
        }}
    )
    return {"message": f"Claim {action.action}d successfully"}

@router.post("/{claim_id}/approve")
async def approve_final_claim(claim_id: str, action: ApprovalAction, current_user: dict = Depends(get_current_user)):
    """Approve a final claim (Site Management Head only)"""
    if current_user["role"] != UserRole.SITE_MGMT_HEAD:
        raise HTTPException(status_code=403, detail="Only Site Management Head can approve")
    
    existing = await db.final_claims.find_one({"id": claim_id}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Claim not found")
    
    new_status = ClaimStatus.APPROVED if action.action == "approve" else ClaimStatus.REJECTED
    
    await db.final_claims.update_one(
        {"id": claim_id},
        {"$set": {
            "status": new_status,
            "approver_id": current_user["user_id"],
            "approval_date": datetime.now(timezone.utc).isoformat(),
            "approval_remarks": action.remarks,
            "updated_at": datetime.now(timezone.utc).isoformat()
        }}
    )
    return {"message": f"Claim {action.action}d successfully"}

@router.post("/{claim_id}/pay")
async def pay_final_claim(claim_id: str, payment: PaymentAction, current_user: dict = Depends(get_current_user)):
    """Record payment for an approved final claim"""
    if current_user["role"] not in [UserRole.FINANCE_EXEC, UserRole.FINANCE_HEAD]:
        raise HTTPException(status_code=403, detail="Only Finance can process payments")
    
    existing = await db.final_claims.find_one({"id": claim_id}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Claim not found")
    
    await db.final_claims.update_one(
        {"id": claim_id},
        {"$set": {
            "status": ClaimStatus.PAID,
            "payment_user_id": current_user["user_id"],
            "payment_date": datetime.now(timezone.utc).isoformat(),
            "payment_reference": payment.payment_reference,
            "updated_at": datetime.now(timezone.utc).isoformat()
        }}
    )
    return {"message": "Payment recorded successfully"}
