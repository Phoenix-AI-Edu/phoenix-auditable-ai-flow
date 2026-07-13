from pydantic import BaseModel, Field
from typing import Optional

class AuditEvent(BaseModel):
    event_id: str
    request_id: str
    correlation_id: str
    event_type: str
    occurred_at: str
    workflow_status: str
    policy_reason_code: Optional[str] = None
    provider_name: Optional[str] = None
    document_ids: Optional[str] = None  # Comma separated
    metadata_json: Optional[str] = None  # JSON string
