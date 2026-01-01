import uuid
from datetime import datetime, timezone
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, ConfigDict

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
