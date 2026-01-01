import uuid
from datetime import datetime

def generate_reference_no(prefix: str) -> str:
    """Generate a unique reference number with timestamp"""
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
