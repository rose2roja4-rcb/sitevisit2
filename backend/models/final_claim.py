import uuid
from datetime import datetime, timezone
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict
from models.enums import ClaimStatus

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
    federation_id: Optional[str] = None
    rbo_id: Optional[str] = None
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
