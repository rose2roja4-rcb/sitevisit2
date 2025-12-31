from fastapi import FastAPI, APIRouter, HTTPException, Depends, UploadFile, File, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
import uuid
import jwt
import base64
import aiofiles
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone, timedelta
from enum import Enum
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ.get('DB_NAME', 'manifest_db')]

# Create uploads directory
UPLOAD_DIR = ROOT_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# JWT Configuration
JWT_SECRET = os.environ.get('JWT_SECRET', 'manifest-secret-key')
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

# Google OAuth
GOOGLE_CLIENT_ID = os.environ.get('GOOGLE_CLIENT_ID', '')

# Create the main app
app = FastAPI(title="MANIFEST - Site Visit Management")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Security
security = HTTPBearer(auto_error=False)

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# ==================== ENUMS ====================

class UserRole(str, Enum):
    CEO = "CEO"
    MARKETING_HEAD = "Marketing Head"
    FEDERATION_PRESIDENT = "Federation President"
    SITE_MGMT_HEAD = "Site Management Dept Head"
    FINANCE_HEAD = "Finance & Accounts Head"
    FINANCE_EXEC = "Finance & Accounts Executive"
    RBO_HEAD = "RBO Head"
    RBO_DEPUTY = "RBO Deputy Head"
    RBU_OWNER = "RBU Owner"
    AFM = "Additional Field Manager"
    WEALTH_ADVISOR = "Wealth Advisor"
    PROJECT_SITE_MANAGER = "Project Site Manager"
    SYSTEM_ADMIN = "System Admin"

class AdvanceStatus(str, Enum):
    DRAFT = "Draft"
    SUBMITTED = "Submitted"
    APPROVED = "Approved"
    REJECTED = "Rejected"
    PAID = "Paid"

class ClaimStatus(str, Enum):
    DRAFT = "Draft"
    SUBMITTED = "Submitted"
    VERIFIED = "Verified"
    APPROVED = "Approved"
    REJECTED = "Rejected"
    PAID = "Paid"

class EntityStatus(str, Enum):
    ACTIVE = "Active"
    INACTIVE = "Inactive"

# ==================== PYDANTIC MODELS ====================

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

class AdvanceRequestBase(BaseModel):
    date_of_travel: str
    project_sites_planned: List[str]
    no_of_people: int
    expected_travel_time: float
    expected_travel_distance: float
    vehicle_type: str  # "OWN" or "HIRED"
    budget_petrol: float = 0
    budget_maintenance: float = 0
    budget_hired_vehicle: float = 0
    budget_pocket_expenses: float = 0
    remarks: Optional[str] = None

class AdvanceRequest(AdvanceRequestBase):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    reference_no: str = ""
    requester_id: str = ""
    federation_id: str = ""
    rbo_id: str = ""
    rbu_id: Optional[str] = None
    total_budget: float = 0
    advance_amount: float = 0
    status: AdvanceStatus = AdvanceStatus.DRAFT
    approver_id: Optional[str] = None
    approval_date: Optional[str] = None
    approval_remarks: Optional[str] = None
    payment_user_id: Optional[str] = None
    payment_date: Optional[str] = None
    payment_reference: Optional[str] = None
    uploaded_file_url: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class TravelPerson(BaseModel):
    name: str
    category: str  # "Manager", "Wealth Advisor", "Buyer"
    aadhar_no: Optional[str] = None

class ProjectVisitDetail(BaseModel):
    project_site_id: str
    project_site_name: str
    arrival_time: str
    booking_details: Optional[str] = None
    buyer_name: Optional[str] = None
    plot_no: Optional[str] = None

class TravelLeg(BaseModel):
    start_place: str
    start_time: str
    end_time: str
    next_place: str
    reason: str
    distance_km: float

class FinalClaimBase(BaseModel):
    linked_advance_id: Optional[str] = None
    no_of_people_travelled: int
    actual_travel_time: float
    actual_travel_distance: float
    vehicle_type: str
    vehicle_number: Optional[str] = None
    vehicle_make: Optional[str] = None
    expense_petrol: float = 0
    expense_maintenance: float = 0
    expense_hired_vehicle: float = 0
    expense_pocket: float = 0
    travel_persons: List[TravelPerson] = []
    project_visits: List[ProjectVisitDetail] = []
    travel_legs: List[TravelLeg] = []
    remarks: Optional[str] = None

class FinalClaim(FinalClaimBase):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    reference_no: str = ""
    claimant_id: str = ""
    federation_id: str = ""
    rbo_id: str = ""
    rbu_id: Optional[str] = None
    total_claim_amount: float = 0
    advance_received: float = 0
    net_claim_amount: float = 0
    status: ClaimStatus = ClaimStatus.DRAFT
    verifier_id: Optional[str] = None
    verification_date: Optional[str] = None
    verification_remarks: Optional[str] = None
    approver_id: Optional[str] = None
    approval_date: Optional[str] = None
    approval_remarks: Optional[str] = None
    payment_user_id: Optional[str] = None
    payment_date: Optional[str] = None
    payment_reference: Optional[str] = None
    photos: List[str] = []
    uploaded_file_url: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class SiteVisitPhoto(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    claim_id: str
    project_site_id: str
    uploaded_by: str
    photo_url: str
    caption: Optional[str] = None
    uploaded_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AIAnalysisRequest(BaseModel):
    start_date: str
    end_date: str
    scope: str  # "company", "federation", "rbo", "rbu"
    scope_id: Optional[str] = None

class AIAnalysisLog(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    run_by_user_id: str
    run_datetime: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    scope: str
    input_parameters: Dict[str, Any]
    raw_reasoning: str
    summarized_insights: str
    suggestions: str

class ApprovalAction(BaseModel):
    action: str  # "approve" or "reject"
    remarks: Optional[str] = None

class PaymentAction(BaseModel):
    payment_reference: str

# ==================== HELPER FUNCTIONS ====================

def create_jwt_token(user_data: dict) -> str:
    payload = {
        "sub": user_data["id"],
        "email": user_data["email"],
        "role": user_data["role"],
        "exp": datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    if not credentials:
        raise HTTPException(status_code=401, detail="Not authenticated")
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user = await db.users.find_one({"id": payload["sub"]}, {"_id": 0})
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

def generate_reference_no(prefix: str) -> str:
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    unique = str(uuid.uuid4())[:4].upper()
    return f"{prefix}-{timestamp}-{unique}"

async def get_user_hierarchy(user: dict) -> dict:
    """Get federation, RBO, RBU IDs for a user"""
    return {
        "federation_id": user.get("federation_id"),
        "rbo_id": user.get("rbo_id"),
        "rbu_id": user.get("rbu_id")
    }

# ==================== AUTH ENDPOINTS ====================

@api_router.post("/auth/google", response_model=TokenResponse)
async def google_auth(request: GoogleAuthRequest):
    try:
        # Verify Google token
        idinfo = id_token.verify_oauth2_token(
            request.credential, 
            google_requests.Request(), 
            GOOGLE_CLIENT_ID
        )
        
        email = idinfo.get("email")
        name = idinfo.get("name", email.split("@")[0])
        picture = idinfo.get("picture", "")
        
        # Check if user exists
        existing_user = await db.users.find_one({"email": email}, {"_id": 0})
        
        if existing_user:
            # Update avatar if changed
            if picture and existing_user.get("avatar_url") != picture:
                await db.users.update_one(
                    {"id": existing_user["id"]},
                    {"$set": {"avatar_url": picture, "updated_at": datetime.now(timezone.utc).isoformat()}}
                )
                existing_user["avatar_url"] = picture
            
            token = create_jwt_token(existing_user)
            return TokenResponse(access_token=token, user=existing_user)
        
        # Create new user with default role
        new_user = User(
            email=email,
            name=name,
            role=UserRole.WEALTH_ADVISOR,
            avatar_url=picture
        )
        user_dict = new_user.model_dump()
        user_dict["created_at"] = user_dict["created_at"].isoformat()
        user_dict["updated_at"] = user_dict["updated_at"].isoformat()
        
        await db.users.insert_one(user_dict)
        
        # Remove MongoDB _id
        user_dict.pop("_id", None)
        
        token = create_jwt_token(user_dict)
        return TokenResponse(access_token=token, user=user_dict)
        
    except ValueError as e:
        logger.error(f"Google auth error: {e}")
        raise HTTPException(status_code=401, detail="Invalid Google token")

@api_router.get("/auth/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    return current_user

# ==================== USER MANAGEMENT ====================

@api_router.get("/users", response_model=List[Dict[str, Any]])
async def get_users(
    current_user: dict = Depends(get_current_user),
    federation_id: Optional[str] = None,
    rbo_id: Optional[str] = None,
    role: Optional[str] = None
):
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

@api_router.post("/users", response_model=Dict[str, Any])
async def create_user(user_data: UserCreate, current_user: dict = Depends(get_current_user)):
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

@api_router.put("/users/{user_id}", response_model=Dict[str, Any])
async def update_user(user_id: str, user_data: UserCreate, current_user: dict = Depends(get_current_user)):
    if current_user["role"] != UserRole.SYSTEM_ADMIN:
        raise HTTPException(status_code=403, detail="Only System Admin can update users")
    
    update_dict = user_data.model_dump()
    update_dict["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    result = await db.users.update_one({"id": user_id}, {"$set": update_dict})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="User not found")
    
    updated = await db.users.find_one({"id": user_id}, {"_id": 0})
    return updated

# ==================== FEDERATION/RBO/RBU/PROJECT SITE CRUD ====================

@api_router.get("/federations", response_model=List[Dict[str, Any]])
async def get_federations(current_user: dict = Depends(get_current_user)):
    federations = await db.federations.find({}, {"_id": 0}).to_list(100)
    return federations

@api_router.post("/federations", response_model=Dict[str, Any])
async def create_federation(data: FederationBase, current_user: dict = Depends(get_current_user)):
    if current_user["role"] != UserRole.SYSTEM_ADMIN:
        raise HTTPException(status_code=403, detail="Only System Admin can create federations")
    
    federation = Federation(**data.model_dump())
    fed_dict = federation.model_dump()
    fed_dict["created_at"] = fed_dict["created_at"].isoformat()
    await db.federations.insert_one(fed_dict)
    fed_dict.pop("_id", None)
    return fed_dict

@api_router.put("/federations/{fed_id}", response_model=Dict[str, Any])
async def update_federation(fed_id: str, data: FederationBase, current_user: dict = Depends(get_current_user)):
    if current_user["role"] != UserRole.SYSTEM_ADMIN:
        raise HTTPException(status_code=403, detail="Only System Admin can update federations")
    
    result = await db.federations.update_one({"id": fed_id}, {"$set": data.model_dump()})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Federation not found")
    
    updated = await db.federations.find_one({"id": fed_id}, {"_id": 0})
    return updated

@api_router.get("/rbos", response_model=List[Dict[str, Any]])
async def get_rbos(current_user: dict = Depends(get_current_user), federation_id: Optional[str] = None):
    query = {}
    if federation_id:
        query["federation_id"] = federation_id
    rbos = await db.rbos.find(query, {"_id": 0}).to_list(100)
    return rbos

@api_router.post("/rbos", response_model=Dict[str, Any])
async def create_rbo(data: RBOBase, current_user: dict = Depends(get_current_user)):
    if current_user["role"] != UserRole.SYSTEM_ADMIN:
        raise HTTPException(status_code=403, detail="Only System Admin can create RBOs")
    
    rbo = RBO(**data.model_dump())
    rbo_dict = rbo.model_dump()
    rbo_dict["created_at"] = rbo_dict["created_at"].isoformat()
    await db.rbos.insert_one(rbo_dict)
    rbo_dict.pop("_id", None)
    return rbo_dict

@api_router.put("/rbos/{rbo_id}", response_model=Dict[str, Any])
async def update_rbo(rbo_id: str, data: RBOBase, current_user: dict = Depends(get_current_user)):
    if current_user["role"] != UserRole.SYSTEM_ADMIN:
        raise HTTPException(status_code=403, detail="Only System Admin can update RBOs")
    
    result = await db.rbos.update_one({"id": rbo_id}, {"$set": data.model_dump()})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="RBO not found")
    
    updated = await db.rbos.find_one({"id": rbo_id}, {"_id": 0})
    return updated

@api_router.get("/rbus", response_model=List[Dict[str, Any]])
async def get_rbus(current_user: dict = Depends(get_current_user), rbo_id: Optional[str] = None):
    query = {}
    if rbo_id:
        query["rbo_id"] = rbo_id
    rbus = await db.rbus.find(query, {"_id": 0}).to_list(100)
    return rbus

@api_router.post("/rbus", response_model=Dict[str, Any])
async def create_rbu(data: RBUBase, current_user: dict = Depends(get_current_user)):
    if current_user["role"] != UserRole.SYSTEM_ADMIN:
        raise HTTPException(status_code=403, detail="Only System Admin can create RBUs")
    
    rbu = RBU(**data.model_dump())
    rbu_dict = rbu.model_dump()
    rbu_dict["created_at"] = rbu_dict["created_at"].isoformat()
    await db.rbus.insert_one(rbu_dict)
    rbu_dict.pop("_id", None)
    return rbu_dict

@api_router.get("/project-sites", response_model=List[Dict[str, Any]])
async def get_project_sites(current_user: dict = Depends(get_current_user), federation_id: Optional[str] = None):
    query = {}
    if federation_id:
        query["federation_id"] = federation_id
    sites = await db.project_sites.find(query, {"_id": 0}).to_list(100)
    return sites

@api_router.post("/project-sites", response_model=Dict[str, Any])
async def create_project_site(data: ProjectSiteBase, current_user: dict = Depends(get_current_user)):
    if current_user["role"] != UserRole.SYSTEM_ADMIN:
        raise HTTPException(status_code=403, detail="Only System Admin can create project sites")
    
    site = ProjectSite(**data.model_dump())
    site_dict = site.model_dump()
    site_dict["created_at"] = site_dict["created_at"].isoformat()
    await db.project_sites.insert_one(site_dict)
    site_dict.pop("_id", None)
    return site_dict

# ==================== ADVANCE REQUEST ENDPOINTS ====================

@api_router.get("/advance-requests", response_model=List[Dict[str, Any]])
async def get_advance_requests(
    current_user: dict = Depends(get_current_user),
    status: Optional[str] = None,
    my_requests: bool = False,
    pending_approval: bool = False
):
    query = {}
    role = current_user["role"]
    
    if my_requests:
        query["requester_id"] = current_user["id"]
    elif pending_approval:
        # RBO Head sees submitted requests from their RBO
        if role == UserRole.RBO_HEAD:
            query["rbo_id"] = current_user.get("rbo_id")
            query["status"] = AdvanceStatus.SUBMITTED
        # Federation President sees approved requests from RBO Heads
        elif role == UserRole.FEDERATION_PRESIDENT:
            query["federation_id"] = current_user.get("federation_id")
            query["status"] = AdvanceStatus.SUBMITTED
            # For requests from RBO heads
        # Finance sees approved requests
        elif role in [UserRole.FINANCE_EXEC, UserRole.FINANCE_HEAD]:
            query["federation_id"] = current_user.get("federation_id")
            query["status"] = AdvanceStatus.APPROVED
    else:
        # Filter by hierarchy for non-admin roles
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
        requester = await db.users.find_one({"id": req.get("requester_id")}, {"_id": 0, "name": 1})
        req["requester_name"] = requester.get("name") if requester else "Unknown"
    
    return requests

@api_router.post("/advance-requests", response_model=Dict[str, Any])
async def create_advance_request(data: AdvanceRequestBase, current_user: dict = Depends(get_current_user)):
    hierarchy = await get_user_hierarchy(current_user)
    
    total_budget = data.budget_petrol + data.budget_maintenance + data.budget_hired_vehicle + data.budget_pocket_expenses
    advance_amount = total_budget * 0.75  # 75% advance
    
    request = AdvanceRequest(
        **data.model_dump(),
        reference_no=generate_reference_no("ADV"),
        requester_id=current_user["id"],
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

@api_router.put("/advance-requests/{request_id}", response_model=Dict[str, Any])
async def update_advance_request(request_id: str, data: AdvanceRequestBase, current_user: dict = Depends(get_current_user)):
    existing = await db.advance_requests.find_one({"id": request_id}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Request not found")
    
    if existing["requester_id"] != current_user["id"]:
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

@api_router.post("/advance-requests/{request_id}/submit")
async def submit_advance_request(request_id: str, current_user: dict = Depends(get_current_user)):
    existing = await db.advance_requests.find_one({"id": request_id}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Request not found")
    
    if existing["requester_id"] != current_user["id"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    if existing["status"] not in [AdvanceStatus.DRAFT, AdvanceStatus.REJECTED]:
        raise HTTPException(status_code=400, detail="Can only submit draft or rejected requests")
    
    await db.advance_requests.update_one(
        {"id": request_id},
        {"$set": {"status": AdvanceStatus.SUBMITTED, "updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    return {"message": "Request submitted successfully"}

@api_router.post("/advance-requests/{request_id}/approve")
async def approve_advance_request(request_id: str, action: ApprovalAction, current_user: dict = Depends(get_current_user)):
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
            "approver_id": current_user["id"],
            "approval_date": datetime.now(timezone.utc).isoformat(),
            "approval_remarks": action.remarks,
            "updated_at": datetime.now(timezone.utc).isoformat()
        }}
    )
    return {"message": f"Request {action.action}d successfully"}

@api_router.post("/advance-requests/{request_id}/pay")
async def pay_advance_request(request_id: str, payment: PaymentAction, current_user: dict = Depends(get_current_user)):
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
            "payment_user_id": current_user["id"],
            "payment_date": datetime.now(timezone.utc).isoformat(),
            "payment_reference": payment.payment_reference,
            "updated_at": datetime.now(timezone.utc).isoformat()
        }}
    )
    return {"message": "Payment recorded successfully"}

# ==================== FINAL CLAIM ENDPOINTS ====================

@api_router.get("/final-claims", response_model=List[Dict[str, Any]])
async def get_final_claims(
    current_user: dict = Depends(get_current_user),
    status: Optional[str] = None,
    my_claims: bool = False,
    pending_verification: bool = False,
    pending_approval: bool = False,
    pending_payment: bool = False
):
    query = {}
    role = current_user["role"]
    
    if my_claims:
        query["claimant_id"] = current_user["id"]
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
        claimant = await db.users.find_one({"id": claim.get("claimant_id")}, {"_id": 0, "name": 1})
        claim["claimant_name"] = claimant.get("name") if claimant else "Unknown"
    
    return claims

@api_router.post("/final-claims", response_model=Dict[str, Any])
async def create_final_claim(data: FinalClaimBase, current_user: dict = Depends(get_current_user)):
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
        claimant_id=current_user["id"],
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

@api_router.post("/final-claims/{claim_id}/submit")
async def submit_final_claim(claim_id: str, current_user: dict = Depends(get_current_user)):
    existing = await db.final_claims.find_one({"id": claim_id}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Claim not found")
    
    if existing["claimant_id"] != current_user["id"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    await db.final_claims.update_one(
        {"id": claim_id},
        {"$set": {"status": ClaimStatus.SUBMITTED, "updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    return {"message": "Claim submitted successfully"}

@api_router.post("/final-claims/{claim_id}/verify")
async def verify_final_claim(claim_id: str, action: ApprovalAction, current_user: dict = Depends(get_current_user)):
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
            "verifier_id": current_user["id"],
            "verification_date": datetime.now(timezone.utc).isoformat(),
            "verification_remarks": action.remarks,
            "updated_at": datetime.now(timezone.utc).isoformat()
        }}
    )
    return {"message": f"Claim {action.action}d successfully"}

@api_router.post("/final-claims/{claim_id}/approve")
async def approve_final_claim(claim_id: str, action: ApprovalAction, current_user: dict = Depends(get_current_user)):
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
            "approver_id": current_user["id"],
            "approval_date": datetime.now(timezone.utc).isoformat(),
            "approval_remarks": action.remarks,
            "updated_at": datetime.now(timezone.utc).isoformat()
        }}
    )
    return {"message": f"Claim {action.action}d successfully"}

@api_router.post("/final-claims/{claim_id}/pay")
async def pay_final_claim(claim_id: str, payment: PaymentAction, current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in [UserRole.FINANCE_EXEC, UserRole.FINANCE_HEAD]:
        raise HTTPException(status_code=403, detail="Only Finance can process payments")
    
    existing = await db.final_claims.find_one({"id": claim_id}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Claim not found")
    
    await db.final_claims.update_one(
        {"id": claim_id},
        {"$set": {
            "status": ClaimStatus.PAID,
            "payment_user_id": current_user["id"],
            "payment_date": datetime.now(timezone.utc).isoformat(),
            "payment_reference": payment.payment_reference,
            "updated_at": datetime.now(timezone.utc).isoformat()
        }}
    )
    return {"message": "Payment recorded successfully"}

# ==================== PHOTO UPLOAD ====================

@api_router.post("/photos/upload")
async def upload_photo(
    claim_id: str,
    project_site_id: str,
    file: UploadFile = File(...),
    caption: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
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
        uploaded_by=current_user["id"],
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

@api_router.get("/photos/{claim_id}")
async def get_claim_photos(claim_id: str, current_user: dict = Depends(get_current_user)):
    photos = await db.site_visit_photos.find({"claim_id": claim_id}, {"_id": 0}).to_list(100)
    return photos

# ==================== AI DOCUMENT EXTRACTION ====================

@api_router.post("/ai/extract-document")
async def extract_document_data(
    file: UploadFile = File(...),
    form_type: str = Query(..., description="advance or claim"),
    current_user: dict = Depends(get_current_user)
):
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage, FileContentWithMimeType
        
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
        
        # Create AI chat
        api_key = os.environ.get("EMERGENT_LLM_KEY")
        
        chat = LlmChat(
            api_key=api_key,
            session_id=f"doc-extract-{uuid.uuid4()}",
            system_message="You are an expert document data extractor. Extract all form fields from the uploaded document and return them as JSON."
        ).with_model("gemini", "gemini-2.5-flash")
        
        file_content = FileContentWithMimeType(
            file_path=str(temp_path),
            mime_type=mime_type
        )
        
        if form_type == "advance":
            prompt = """Extract all data from this Site Visit Advance Request form (Annexure-A).
Return a JSON object with these fields:
- date_of_travel: string (date)
- project_sites_planned: array of strings
- no_of_people: number
- expected_travel_time: number (hours)
- expected_travel_distance: number (km)
- vehicle_type: "OWN" or "HIRED"
- budget_petrol: number
- budget_maintenance: number
- budget_hired_vehicle: number
- budget_pocket_expenses: number
- remarks: string (optional)

Only return the JSON, no other text."""
        else:
            prompt = """Extract all data from this Site Visit Final Claim form (Annexure-B).
Return a JSON object with these fields:
- no_of_people_travelled: number
- actual_travel_time: number (hours)
- actual_travel_distance: number (km)
- vehicle_type: "OWN" or "HIRED"
- vehicle_number: string
- vehicle_make: string
- expense_petrol: number
- expense_maintenance: number
- expense_hired_vehicle: number
- expense_pocket: number
- travel_persons: array of {name, category, aadhar_no}
- project_visits: array of {project_site_name, arrival_time, buyer_name, plot_no}
- travel_legs: array of {start_place, start_time, end_time, next_place, reason, distance_km}
- remarks: string (optional)

Only return the JSON, no other text."""
        
        message = UserMessage(text=prompt, file_contents=[file_content])
        response = await chat.send_message(message)
        
        # Clean up temp file
        os.remove(temp_path)
        
        # Parse JSON from response
        import json
        # Try to extract JSON from response
        response_text = response.strip()
        if response_text.startswith("```"):
            response_text = response_text.split("```")[1]
            if response_text.startswith("json"):
                response_text = response_text[4:]
        
        extracted_data = json.loads(response_text)
        
        return {"extracted_data": extracted_data, "raw_response": response}
        
    except Exception as e:
        logger.error(f"Document extraction error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to extract document data: {str(e)}")

# ==================== AI TEAM ANALYSIS ====================

@api_router.post("/ai/analyze-team")
async def analyze_team_performance(request: AIAnalysisRequest, current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in [UserRole.CEO, UserRole.MARKETING_HEAD, UserRole.FEDERATION_PRESIDENT, 
                                     UserRole.FINANCE_HEAD, UserRole.RBO_HEAD]:
        raise HTTPException(status_code=403, detail="Not authorized to view AI analysis")
    
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        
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
        
        # Create AI chat
        api_key = os.environ.get("EMERGENT_LLM_KEY")
        
        chat = LlmChat(
            api_key=api_key,
            session_id=f"team-analysis-{uuid.uuid4()}",
            system_message="You are a business analyst expert in real estate marketing team performance."
        ).with_model("openai", "gpt-5.2")
        
        prompt = f"""Analyze this team performance data for a real estate marketing company:

Date Range: {request.start_date} to {request.end_date}
Scope: {request.scope}

Summary:
- Total Advance Requests: {total_advances}
- Total Final Claims: {total_claims}
- Total Advance Amount: ₹{total_advance_amount:,.2f}
- Total Claim Amount: ₹{total_claim_amount:,.2f}
- Total Users: {len(users)}
- Active Users (with site visits): {len(active_user_ids)}
- Inactive Users: {len(inactive_users)}

Inactive Users:
{[u['name'] + ' (' + u['role'] + ')' for u in inactive_users[:10]]}

Provide analysis in this format:
1. ACTIVITY LEVELS: Overall assessment of marketing activity
2. TOP PERFORMERS: Identify highly active people/teams (if data allows)
3. INACTIVE MEMBERS: List people with no activity and recommendations
4. EXPENSE ANALYSIS: Patterns in expenses vs results
5. SUGGESTIONS: 3-5 actionable suggestions for better company money management

Be specific and actionable. Use bullet points."""

        message = UserMessage(text=prompt)
        response = await chat.send_message(message)
        
        # Save analysis log
        log = AIAnalysisLog(
            run_by_user_id=current_user["id"],
            scope=request.scope,
            input_parameters={
                "start_date": request.start_date,
                "end_date": request.end_date,
                "scope_id": request.scope_id
            },
            raw_reasoning=response,
            summarized_insights=response,
            suggestions=""
        )
        
        log_dict = log.model_dump()
        log_dict["run_datetime"] = log_dict["run_datetime"].isoformat()
        await db.ai_analysis_logs.insert_one(log_dict)
        
        return {
            "analysis": response,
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

# ==================== DASHBOARD / MIS ====================

@api_router.get("/dashboard/stats")
async def get_dashboard_stats(current_user: dict = Depends(get_current_user)):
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

@api_router.get("/dashboard/chart-data")
async def get_chart_data(
    current_user: dict = Depends(get_current_user),
    period: str = "month"
):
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

# ==================== STATUS CHECK ====================

@api_router.get("/")
async def root():
    return {"message": "MANIFEST API - Site Visit Management System", "version": "1.0.0"}

@api_router.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now(timezone.utc).isoformat()}

# Include the router in the main app
app.include_router(api_router)

# Mount uploads directory
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
