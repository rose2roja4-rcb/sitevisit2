from datetime import datetime, timezone
from typing import Dict, Any
from fastapi import APIRouter, Depends

from database import db
from models import AdvanceStatus, ClaimStatus, UserRole
from services.auth_service import get_current_user

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/stats")
async def get_dashboard_stats(current_user: dict = Depends(get_current_user)):
    """Get dashboard statistics based on user role"""
    role = current_user["role"]
    query = {}
    
    # Filter by hierarchy
    if role not in [UserRole.CEO, UserRole.MARKETING_HEAD, UserRole.SYSTEM_ADMIN]:
        if current_user.get("federation_id"):
            query["federation_id"] = current_user["federation_id"]
        if role in [UserRole.RBO_HEAD, UserRole.RBO_DEPUTY] and current_user.get("rbo_id"):
            query["rbo_id"] = current_user["rbo_id"]
        elif current_user.get("rbu_id"):
            query["rbu_id"] = current_user["rbu_id"]
    
    # Get counts
    total_advances = await db.advance_requests.count_documents(query)
    pending_advances = await db.advance_requests.count_documents({**query, "status": AdvanceStatus.SUBMITTED})
    approved_advances = await db.advance_requests.count_documents({**query, "status": AdvanceStatus.APPROVED})
    paid_advances = await db.advance_requests.count_documents({**query, "status": AdvanceStatus.PAID})
    
    total_claims = await db.final_claims.count_documents(query)
    pending_claims = await db.final_claims.count_documents({**query, "status": ClaimStatus.SUBMITTED})
    approved_claims = await db.final_claims.count_documents({**query, "status": ClaimStatus.APPROVED})
    paid_claims = await db.final_claims.count_documents({**query, "status": ClaimStatus.PAID})
    
    # Get totals
    advances = await db.advance_requests.find({**query, "status": AdvanceStatus.PAID}, {"_id": 0, "advance_amount": 1}).to_list(1000)
    total_advance_paid = sum(a.get("advance_amount", 0) for a in advances)
    
    claims = await db.final_claims.find({**query, "status": ClaimStatus.PAID}, {"_id": 0, "net_claim_amount": 1}).to_list(1000)
    total_claims_paid = sum(c.get("net_claim_amount", 0) for c in claims)
    
    return {
        "advances": {
            "total": total_advances,
            "pending": pending_advances,
            "approved": approved_advances,
            "paid": paid_advances,
            "total_amount_paid": total_advance_paid
        },
        "claims": {
            "total": total_claims,
            "pending": pending_claims,
            "approved": approved_claims,
            "paid": paid_claims,
            "total_amount_paid": total_claims_paid
        },
        "site_visits": {
            "this_month": total_claims,  # Simplified
            "avg_cost": total_claims_paid / total_claims if total_claims > 0 else 0
        }
    }

@router.get("/chart-data")
async def get_chart_data(
    current_user: dict = Depends(get_current_user),
    period: str = "month"
):
    """Get chart data for dashboard visualizations"""
    # Simplified chart data
    return {
        "visits_by_month": [
            {"month": "Jan", "visits": 45},
            {"month": "Feb", "visits": 52},
            {"month": "Mar", "visits": 48},
            {"month": "Apr", "visits": 61},
            {"month": "May", "visits": 55},
            {"month": "Jun", "visits": 67}
        ],
        "expenses_by_category": [
            {"category": "Petrol/Diesel", "amount": 125000},
            {"category": "Vehicle Maintenance", "amount": 35000},
            {"category": "Hired Vehicle", "amount": 45000},
            {"category": "Pocket Expenses", "amount": 28000}
        ],
        "top_performers": [
            {"name": "Rahul Sharma", "visits": 23, "bookings": 5},
            {"name": "Priya Patel", "visits": 19, "bookings": 4},
            {"name": "Amit Kumar", "visits": 17, "bookings": 3}
        ]
    }
