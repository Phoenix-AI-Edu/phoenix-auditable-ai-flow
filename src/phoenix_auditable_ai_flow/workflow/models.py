from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class WorkflowStatus(str, Enum):
    RECEIVED = "RECEIVED"
    INPUT_BLOCKED = "INPUT_BLOCKED"
    KNOWLEDGE_RETRIEVED = "KNOWLEDGE_RETRIEVED"
    MODEL_COMPLETED = "MODEL_COMPLETED"
    OUTPUT_APPROVED = "OUTPUT_APPROVED"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"
    REVIEW_APPROVED = "REVIEW_APPROVED"
    REVIEW_REJECTED = "REVIEW_REJECTED"
    FAILED = "FAILED"

class AnswerType(str, Enum):
    SUPPORTED_ANSWER = "SUPPORTED_ANSWER"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"
    POLICY_BLOCKED = "POLICY_BLOCKED"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"
    SYSTEM_ERROR = "SYSTEM_ERROR"

class PolicyDecision(BaseModel):
    decision: str  # e.g., "ALLOW" or "BLOCK"
    reason_code: str
    human_readable_reason: str
    policy_version: str
    requires_review: bool
    metadata: Dict[str, Any] = Field(default_factory=dict)

class Citation(BaseModel):
    document_id: str
    clause_id: str
    document_version: str
    effective_date: str
    excerpt_hash: str

class WorkflowRequest(BaseModel):
    request_id: str
    question: str
    requested_at: str
    correlation_id: str

class WorkflowResponse(BaseModel):
    request_id: str
    answer_type: AnswerType
    answer: str
    citations: List[Citation] = Field(default_factory=list)
    workflow_status: WorkflowStatus
    review_id: Optional[str] = None
    audit_correlation_id: str
