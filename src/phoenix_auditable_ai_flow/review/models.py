from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

class ReviewRecord(BaseModel):
    review_id: str
    request_id: str
    status: str  # PENDING, APPROVED, REJECTED
    reason: str
    created_at: str
    decided_at: Optional[str] = None
    decision: Optional[str] = None  # e.g., "APPROVE", "REJECT"
    pending_response: Dict[str, Any] = Field(default_factory=dict)
