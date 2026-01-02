from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Depends

from database import db
from models import AdvanceRequestBase, AdvanceRequest, AdvanceStatus, UserRole, ApprovalAction, PaymentAction
from services.auth_service import get_current_user
from utils.helpers import generate_reference_no, get_user_hierarchy

router = APIRouter(prefix="/advance-requests", tags=["Advance Requests"])

@router.get("", response_model=List[Dict[str, Any]])
async def get_advance_requests(
    current_user: dict = Depends(get_current_user),
    status: Optional[str] = None,
    my_requests: bool = False,
    pending_approval: bool = False
):
    """Get advance requests with filters based on user role"""
    query = {}
    role = current_user["role"]
    
    if my_requests:
        query["requester_id"] = current_user["user_id"]
    elif pending_approval:
        if role == UserRole.RBO_HEAD:
            query["rbo_id"] = current_user.get("rbo_id")
            query["status"] = AdvanceStatus.SUBMITTED
        elif role == UserRole.FEDERATION_PRESIDENT:
            query["federation_id"] = current_user.get("federation_id")
            query["status"] = AdvanceStatus.SUBMITTED
        elif role in [UserRole.FINANCE_EXEC, UserRole.FINANCE_HEAD]:
            query["federation_id"] = current_user.get("federation_id")
            query["status"] = AdvanceStatus.APPROVED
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
    
    requests = await db.advance_requests.find(query, {"_id": 0}).sort("created_at", -1).to_list(500)
    
    # Enrich with requester name
    for req in requests:
        requester = await db.users.find_one({"user_id": req.get("requester_id")}, {"_id": 0, "name": 1})
        req["requester_name"] = requester.get("name") if requester else "Unknown"
    
    return requests

@router.post("", response_model=Dict[str, Any])
async def create_advance_request(data: AdvanceRequestBase, current_user: dict = Depends(get_current_user)):
    """Create a new advance request"""
    hierarchy = await get_user_hierarchy(current_user)
    
    total_budget = data.budget_petrol + data.budget_maintenance + data.budget_hired_vehicle + data.budget_pocket_expenses
    advance_amount = total_budget * 0.75  # 75% advance
    
    request = AdvanceRequest(
        **data.model_dump(),
        reference_no=generate_reference_no("ADV"),
        requester_id=current_user["user_id"],
        federation_id=hierarchy.get("federation_id", ""),
        rbo_id=hierarchy.get("rbo_id", ""),
        rbu_id=hierarchy.get("rbu_id"),
        total_budget=total_budget,
        advance_amount=advance_amount,
        status=AdvanceStatus.DRAFT
    )
    
    req_dict = request.model_dump()
    req_dict["created_at"] = req_dict["created_at"].isoformat()
    req_dict["updated_at"] = req_dict["updated_at"].isoformat()
    
    await db.advance_requests.insert_one(req_dict)
    req_dict.pop("_id", None)
    return req_dict

@router.put("/{request_id}", response_model=Dict[str, Any])
async def update_advance_request(request_id: str, data: AdvanceRequestBase, current_user: dict = Depends(get_current_user)):
    """Update an existing advance request"""
    existing = await db.advance_requests.find_one({"id": request_id}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Request not found")
    
    if existing["requester_id"] != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Not authorized to edit this request")
    
    if existing["status"] not in [AdvanceStatus.DRAFT, AdvanceStatus.REJECTED]:
        raise HTTPException(status_code=400, detail="Cannot edit request in current status")
    
    total_budget = data.budget_petrol + data.budget_maintenance + data.budget_hired_vehicle + data.budget_pocket_expenses
    advance_amount = total_budget * 0.75
    
    update_dict = data.model_dump()
    update_dict["total_budget"] = total_budget
    update_dict["advance_amount"] = advance_amount
    update_dict["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    await db.advance_requests.update_one({"id": request_id}, {"$set": update_dict})
    updated = await db.advance_requests.find_one({"id": request_id}, {"_id": 0})
    return updated

@router.post("/{request_id}/submit")
async def submit_advance_request(request_id: str, current_user: dict = Depends(get_current_user)):
    """Submit an advance request for approval"""
    existing = await db.advance_requests.find_one({"id": request_id}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Request not found")
    
    if existing["requester_id"] != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    if existing["status"] not in [AdvanceStatus.DRAFT, AdvanceStatus.REJECTED]:
        raise HTTPException(status_code=400, detail="Can only submit draft or rejected requests")
    
    await db.advance_requests.update_one(
        {"id": request_id},
        {"$set": {"status": AdvanceStatus.SUBMITTED, "updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    return {"message": "Request submitted successfully"}

@router.post("/{request_id}/approve")
async def approve_advance_request(request_id: str, action: ApprovalAction, current_user: dict = Depends(get_current_user)):
    """Approve or reject an advance request"""
    existing = await db.advance_requests.find_one({"id": request_id}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Request not found")
    
    role = current_user["role"]
    
    # Check authorization
    if role == UserRole.RBO_HEAD:
        if existing["rbo_id"] != current_user.get("rbo_id"):
            raise HTTPException(status_code=403, detail="Not authorized for this RBO")
    elif role == UserRole.FEDERATION_PRESIDENT:
        if existing["federation_id"] != current_user.get("federation_id"):
            raise HTTPException(status_code=403, detail="Not authorized for this Federation")
    else:
        raise HTTPException(status_code=403, detail="Not authorized to approve")
    
    new_status = AdvanceStatus.APPROVED if action.action == "approve" else AdvanceStatus.REJECTED
    
    await db.advance_requests.update_one(
        {"id": request_id},
        {"$set": {
            "status": new_status,
            "approver_id": current_user["user_id"],
            "approval_date": datetime.now(timezone.utc).isoformat(),
            "approval_remarks": action.remarks,
            "updated_at": datetime.now(timezone.utc).isoformat()
        }}
    )
    return {"message": f"Request {action.action}d successfully"}

@router.post("/{request_id}/pay")
async def pay_advance_request(request_id: str, payment: PaymentAction, current_user: dict = Depends(get_current_user)):
    """Record payment for an approved advance request"""
    if current_user["role"] not in [UserRole.FINANCE_EXEC, UserRole.FINANCE_HEAD]:
        raise HTTPException(status_code=403, detail="Only Finance can process payments")
    
    existing = await db.advance_requests.find_one({"id": request_id}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Request not found")
    
    if existing["status"] != AdvanceStatus.APPROVED:
        raise HTTPException(status_code=400, detail="Can only pay approved requests")
    
    await db.advance_requests.update_one(
        {"id": request_id},
        {"$set": {
            "status": AdvanceStatus.PAID,
            "payment_user_id": current_user["user_id"],
            "payment_date": datetime.now(timezone.utc).isoformat(),
            "payment_reference": payment.payment_reference,
            "updated_at": datetime.now(timezone.utc).isoformat()
        }}
    )
    return {"message": "Payment recorded successfully"}
