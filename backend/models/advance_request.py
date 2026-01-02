import uuid
from datetime import datetime, timezone
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict
from models.enums import AdvanceStatus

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
    federation_id: Optional[str] = None
    rbo_id: Optional[str] = None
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

class ApprovalAction(BaseModel):
    action: str  # "approve" or "reject"
    remarks: Optional[str] = None

class PaymentAction(BaseModel):
    payment_reference: str
