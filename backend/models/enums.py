from enum import Enum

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
