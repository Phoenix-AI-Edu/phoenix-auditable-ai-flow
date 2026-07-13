from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class QuestionRequest(BaseModel):
    question: str = Field(..., description="The query question string regarding HR regulations.")
    correlation_id: str = Field(..., description="Client-side identifier to correlate asynchronous request sequences.")

class CitationSchema(BaseModel):
    document_id: str = Field(..., description="The document identifier matched in the knowledge database.")
    clause_id: str = Field(..., description="The matching clause ID within the document.")
    document_version: str = Field(..., description="Version of the cited document.")
    effective_date: str = Field(..., description="Effective date of the cited document.")
    excerpt_hash: str = Field(..., description="SHA-256 hash of the cited clause text for integrity validation.")

class QuestionResponse(BaseModel):
    request_id: str = Field(..., description="Unique system-generated ID for this query request. Used to query audit log trails.")
    answer_type: str = Field(..., description="Category of response: SUPPORTED_ANSWER, POLICY_BLOCKED, REVIEW_REQUIRED, INSUFFICIENT_EVIDENCE, SYSTEM_ERROR.")
    answer: str = Field(..., description="Synthesized response answer string based on matched policy evidence.")
    citations: List[CitationSchema] = Field(default=[], description="List of document citations supporting the answer.")
    workflow_status: str = Field(..., description="The current workflow execution status (e.g., OUTPUT_APPROVED, REVIEW_REQUIRED).")
    review_id: Optional[str] = Field(default=None, description="ID generated if policy conflict triggers human-in-the-loop (HITL) review. Pass this to approve/reject endpoints. Null if resolved automatically.")
    audit_correlation_id: str = Field(..., description="Client-supplied correlation ID logged in the audit trail.")

class ReviewResponseSchema(BaseModel):
    review_id: str = Field(..., description="Unique ID for the manual review event. Used to approve or reject the review.")
    request_id: str = Field(..., description="Unique ID of the query request associated with this manual review.")
    status: str = Field(..., description="Current status of the review (e.g., PENDING, APPROVED, REJECTED).")
    reason: str = Field(..., description="Reason why the manual review was triggered (e.g. policy conflict).")
    created_at: str = Field(..., description="Timestamp when the review record was created.")
    decided_at: Optional[str] = Field(default=None, description="Timestamp when the review decision was made.")
    decision: Optional[str] = Field(default=None, description="Decision made by operator: APPROVED, REJECTED.")

class AuditEventSchema(BaseModel):
    event_id: str = Field(..., description="Unique ID of the audit event record.")
    request_id: str = Field(..., description="The ID of the query request associated with this audit event.")
    correlation_id: str = Field(..., description="Correlation ID of the request.")
    event_type: str = Field(..., description="Type of audit event (e.g., REQUEST_RECEIVED, KNOWLEDGE_RETRIEVED, REVIEW_TRIGGERED, REVIEW_RESOLVED).")
    occurred_at: str = Field(..., description="Timestamp when the event occurred.")
    workflow_status: str = Field(..., description="Workflow status at the time of this event.")
    policy_reason_code: Optional[str] = Field(default=None, description="Reason code indicating policies triggered (e.g., POLICY_CONFLICT).")
    provider_name: Optional[str] = Field(default=None, description="Model provider name used if applicable.")
    document_ids: Optional[str] = Field(default=None, description="IDs of documents retrieved or matched.")
    metadata_json: Optional[str] = Field(default=None, description="JSON string containing diagnostic metadata summaries.")

class ErrorResponse(BaseModel):
    error_code: str = Field(..., description="System error code indicating the failure type.")
    message: str = Field(..., description="Redacted user-safe error message.")
    request_id: str = Field(..., description="Request ID associated with the failure.")
