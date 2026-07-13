import os
import copy
import uuid
from typing import List, Optional
from datetime import datetime
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from phoenix_auditable_ai_flow.settings import settings
from phoenix_auditable_ai_flow.api.schemas import (
    QuestionRequest, QuestionResponse, ReviewResponseSchema, AuditEventSchema, ErrorResponse, CitationSchema
)
from phoenix_auditable_ai_flow.workflow.models import (
    WorkflowRequest, WorkflowStatus, AnswerType, Citation
)
from phoenix_auditable_ai_flow.workflow.orchestrator import WorkflowOrchestrator
from phoenix_auditable_ai_flow.policies.input_policy import InputPolicy
from phoenix_auditable_ai_flow.policies.output_policy import OutputPolicy
from phoenix_auditable_ai_flow.providers.mock_model import MockModelProvider
from phoenix_auditable_ai_flow.providers.markdown_knowledge import MarkdownKnowledgeProvider
from phoenix_auditable_ai_flow.audit.sqlite_repository import SqliteAuditRepository
from phoenix_auditable_ai_flow.audit.models import AuditEvent
from phoenix_auditable_ai_flow.audit.redaction import redact_text
from phoenix_auditable_ai_flow.review.memory_repository import MemoryReviewRepository
from phoenix_auditable_ai_flow.review.models import ReviewRecord

app = FastAPI(title="Phoenix Auditable AI Flow API")

# Dynamically set absolute paths relative to execution folder
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
DATA_DIR = os.path.join(BASE_DIR, "examples", "hr_policy_assistant", "data")
DB_PATH = os.path.join(BASE_DIR, settings.db_path)

# Initialize components
input_policy = InputPolicy()
output_policy = OutputPolicy()
knowledge_provider = MarkdownKnowledgeProvider(data_dir=DATA_DIR)
model_provider = MockModelProvider()
audit_repo = SqliteAuditRepository(db_path=DB_PATH)
review_repo = MemoryReviewRepository()

orchestrator = WorkflowOrchestrator(
    input_policy=input_policy,
    output_policy=output_policy,
    knowledge_provider=knowledge_provider,
    model_provider=model_provider,
    audit_repo=audit_repo,
    review_repo=review_repo
)

# Global exception handler to fail closed and redact internal tracebacks
@app.exception_handler(Exception)
def global_exception_handler(request: Request, exc: Exception):
    req_id = getattr(request.state, "request_id", "N/A")
    # Generic unhandled exception
    err_msg = "An unexpected internal server error occurred."
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error_code": "INTERNAL_SERVER_ERROR",
            "message": err_msg,
            "request_id": req_id
        }
    )

# Explicit handler for HTTPException to output top-level error_code and message
@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException):
    req_id = getattr(request.state, "request_id", "N/A")
    if isinstance(exc.detail, dict):
        content = {"request_id": req_id, **exc.detail}
        return JSONResponse(status_code=exc.status_code, content=content)
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "error_code": "INTERNAL_SERVER_ERROR" if exc.status_code == 500 else "BAD_REQUEST",
            "message": exc.detail,
            "request_id": req_id
        }
    )

# Middleware to bind request_id
@app.middleware("http")
async def bind_request_id_middleware(request: Request, call_next):
    req_id = str(uuid.uuid4())
    request.state.request_id = req_id
    response = await call_next(request)
    response.headers["X-Request-ID"] = req_id
    return response

@app.get("/health")
def health():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat() + "Z"}

@app.post("/v1/questions", response_model=QuestionResponse)
def ask_question(req: QuestionRequest, request: Request):
    req_id = request.state.request_id
    
    wf_req = WorkflowRequest(
        request_id=req_id,
        question=req.question,
        requested_at=datetime.utcnow().isoformat() + "Z",
        correlation_id=req.correlation_id
    )
    
    res = orchestrator.process(wf_req)
    
    return QuestionResponse(
        request_id=res.request_id,
        answer_type=res.answer_type.value,
        answer=res.answer,
        citations=[CitationSchema(**c.model_dump()) for c in res.citations],
        workflow_status=res.workflow_status.value,
        review_id=res.review_id,
        audit_correlation_id=res.audit_correlation_id
    )

@app.get("/v1/reviews/{review_id}", response_model=ReviewResponseSchema)
def get_review(review_id: str):
    record = review_repo.find_by_id(review_id)
    if not record:
        raise HTTPException(status_code=404, detail="Review record not found.")
    return ReviewResponseSchema(
        review_id=record.review_id,
        request_id=record.request_id,
        status=record.status,
        reason=record.reason,
        created_at=record.created_at,
        decided_at=record.decided_at,
        decision=record.decision
    )

@app.post("/v1/reviews/{review_id}/approve", response_model=QuestionResponse)
def approve_review(review_id: str, request: Request):
    record = review_repo.find_by_id(review_id)
    if not record:
        raise HTTPException(status_code=404, detail="Review record not found.")
    
    if record.status != "PENDING":
        raise HTTPException(status_code=400, detail=f"Review is already resolved: {record.status}.")
    
    # 1. Deep copy original state for rollback safety
    record_backup = copy.deepcopy(record)
    
    # 2. Transition to candidate state and save
    record.status = "APPROVED"
    record.decision = "APPROVE"
    record.decided_at = datetime.utcnow().isoformat() + "Z"
    review_repo.save(record)
    
    # 3. Attempt to save the audit log
    try:
        event_id = str(uuid.uuid4())
        audit_repo.save(AuditEvent(
            event_id=event_id,
            request_id=record.request_id,
            correlation_id=record.pending_response["audit_correlation_id"],
            event_type="REVIEW_RESOLVED",
            occurred_at=record.decided_at,
            workflow_status=WorkflowStatus.REVIEW_APPROVED.value,
            policy_reason_code="OPERATOR_APPROVED",
            metadata_json=None
        ))
    except Exception as audit_exc:
        # 4. Rollback to original state if audit fails
        try:
            review_repo.save(record_backup)
        except Exception as rollback_exc:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={
                    "error_code": "REVIEW_TRANSACTION_UNRECOVERABLE",
                    "message": "The review transaction could not be completed safely."
                }
            )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error_code": "REVIEW_AUDIT_FAILED",
                "message": "Review decision was not committed. The review remains pending."
            }
        )
    
    pending = record.pending_response
    return QuestionResponse(
        request_id=record.request_id,
        answer_type=AnswerType.SUPPORTED_ANSWER.value,
        answer=pending["answer"],
        citations=[CitationSchema(**c) for c in pending["citations"]],
        workflow_status=WorkflowStatus.REVIEW_APPROVED.value,
        review_id=record.review_id,
        audit_correlation_id=pending["audit_correlation_id"]
    )

@app.post("/v1/reviews/{review_id}/reject", response_model=QuestionResponse)
def reject_review(review_id: str, request: Request):
    record = review_repo.find_by_id(review_id)
    if not record:
        raise HTTPException(status_code=404, detail="Review record not found.")
    
    if record.status != "PENDING":
        raise HTTPException(status_code=400, detail=f"Review is already resolved: {record.status}.")
    
    # 1. Deep copy original state for rollback safety
    record_backup = copy.deepcopy(record)
    
    # 2. Transition to candidate state and save
    record.status = "REJECTED"
    record.decision = "REJECT"
    record.decided_at = datetime.utcnow().isoformat() + "Z"
    review_repo.save(record)
    
    # 3. Attempt to save the audit log
    try:
        event_id = str(uuid.uuid4())
        audit_repo.save(AuditEvent(
            event_id=event_id,
            request_id=record.request_id,
            correlation_id=record.pending_response["audit_correlation_id"],
            event_type="REVIEW_RESOLVED",
            occurred_at=record.decided_at,
            workflow_status=WorkflowStatus.REVIEW_REJECTED.value,
            policy_reason_code="OPERATOR_REJECTED",
            metadata_json=None
        ))
    except Exception as audit_exc:
        # 4. Rollback to original state if audit fails
        try:
            review_repo.save(record_backup)
        except Exception as rollback_exc:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={
                    "error_code": "REVIEW_TRANSACTION_UNRECOVERABLE",
                    "message": "The review transaction could not be completed safely."
                }
            )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error_code": "REVIEW_AUDIT_FAILED",
                "message": "Review decision was not committed. The review remains pending."
            }
        )
    
    pending = record.pending_response
    return QuestionResponse(
        request_id=record.request_id,
        answer_type=AnswerType.POLICY_BLOCKED.value,
        answer="Operator rejected the model output.",
        citations=[],
        workflow_status=WorkflowStatus.REVIEW_REJECTED.value,
        review_id=record.review_id,
        audit_correlation_id=pending["audit_correlation_id"]
    )

@app.get("/v1/audit/{request_id}", response_model=List[AuditEventSchema])
def get_audit(request_id: str):
    events = audit_repo.find_by_request_id(request_id)
    schema_events = []
    for e in events:
        schema_events.append(AuditEventSchema(
            event_id=e.event_id,
            request_id=e.request_id,
            correlation_id=e.correlation_id,
            event_type=e.event_type,
            occurred_at=e.occurred_at,
            workflow_status=e.workflow_status,
            policy_reason_code=e.policy_reason_code,
            provider_name=e.provider_name,
            document_ids=e.document_ids,
            metadata_json=e.metadata_json  # Already redacted in SQLite Repository
        ))
    return schema_events
