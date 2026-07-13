import os
import sqlite3
import pytest
from datetime import datetime
from phoenix_auditable_ai_flow.workflow.orchestrator import WorkflowOrchestrator
from phoenix_auditable_ai_flow.workflow.models import (
    WorkflowRequest, WorkflowStatus, AnswerType
)
from phoenix_auditable_ai_flow.policies.input_policy import InputPolicy
from phoenix_auditable_ai_flow.policies.output_policy import OutputPolicy
from phoenix_auditable_ai_flow.providers.mock_model import MockModelProvider
from phoenix_auditable_ai_flow.providers.markdown_knowledge import MarkdownKnowledgeProvider
from phoenix_auditable_ai_flow.audit.sqlite_repository import SqliteAuditRepository
from phoenix_auditable_ai_flow.review.memory_repository import MemoryReviewRepository

# Paths
TEST_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(os.path.dirname(TEST_DIR), "examples", "hr_policy_assistant", "data")
DB_PATH = os.path.join(TEST_DIR, "test_audit.db")

@pytest.fixture
def clean_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    yield DB_PATH
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

def test_workflow_end_to_end(clean_db):
    audit_repo = SqliteAuditRepository(clean_db)
    review_repo = MemoryReviewRepository()
    orchestrator = WorkflowOrchestrator(
        input_policy=InputPolicy(),
        output_policy=OutputPolicy(),
        knowledge_provider=MarkdownKnowledgeProvider(data_dir=DATA_DIR),
        model_provider=MockModelProvider(),
        audit_repo=audit_repo,
        review_repo=review_repo
    )

    req = WorkflowRequest(
        request_id="req-1",
        question="Can I work remotely?",
        requested_at=datetime.utcnow().isoformat() + "Z",
        correlation_id="corr-1"
    )

    res = orchestrator.process(req, as_of="2026-07-12")
    assert res.answer_type == AnswerType.SUPPORTED_ANSWER
    assert res.workflow_status == WorkflowStatus.OUTPUT_APPROVED
    assert "remote" in res.answer.lower()
    
    # Audit log check
    events = audit_repo.find_by_request_id("req-1")
    assert len(events) > 0
    assert events[0].workflow_status == WorkflowStatus.RECEIVED.value
    assert events[-1].workflow_status == WorkflowStatus.OUTPUT_APPROVED.value

def test_workflow_conflict_triggers_review(clean_db):
    audit_repo = SqliteAuditRepository(clean_db)
    review_repo = MemoryReviewRepository()
    orchestrator = WorkflowOrchestrator(
        input_policy=InputPolicy(),
        output_policy=OutputPolicy(),
        knowledge_provider=MarkdownKnowledgeProvider(data_dir=DATA_DIR),
        model_provider=MockModelProvider(),
        audit_repo=audit_repo,
        review_repo=review_repo
    )

    # Query matches both DOC-002 (standard travel) and DOC-003 (emergency travel)
    req = WorkflowRequest(
        request_id="req-conflict",
        question="What is the travel reimbursement limit under emergency CFO authorization?",
        requested_at=datetime.utcnow().isoformat() + "Z",
        correlation_id="corr-conflict"
    )

    res = orchestrator.process(req, as_of="2026-07-12")
    assert res.answer_type == AnswerType.REVIEW_REQUIRED
    assert res.workflow_status == WorkflowStatus.REVIEW_REQUIRED
    assert res.review_id is not None

    # Check that a review record exists
    record = review_repo.find_by_id(res.review_id)
    assert record is not None
    assert record.status == "PENDING"
    assert record.request_id == "req-conflict"

def test_workflow_fail_closed_on_audit_error(clean_db):
    class BrokenAuditRepository(SqliteAuditRepository):
        def save(self, event):
            # database failure simulation
            raise sqlite3.OperationalError("Simulated database failure.")

    audit_repo = BrokenAuditRepository(clean_db)
    review_repo = MemoryReviewRepository()
    orchestrator = WorkflowOrchestrator(
        input_policy=InputPolicy(),
        output_policy=OutputPolicy(),
        knowledge_provider=MarkdownKnowledgeProvider(data_dir=DATA_DIR),
        model_provider=MockModelProvider(),
        audit_repo=audit_repo,
        review_repo=review_repo
    )

    req = WorkflowRequest(
        request_id="req-broken",
        question="Can I work remotely?",
        requested_at=datetime.utcnow().isoformat() + "Z",
        correlation_id="corr-broken"
    )

    res = orchestrator.process(req, as_of="2026-07-12")
    assert res.answer_type == AnswerType.SYSTEM_ERROR
    assert res.workflow_status == WorkflowStatus.FAILED

def test_workflow_clock_override_date_consistency(clean_db):
    from phoenix_auditable_ai_flow.settings import settings
    settings.clock_override = "2020-01-01"
    
    audit_repo = SqliteAuditRepository(clean_db)
    review_repo = MemoryReviewRepository()
    knowledge_provider = MarkdownKnowledgeProvider(data_dir=DATA_DIR)
    
    searched_dates = []
    list_active_dates = []
    
    orig_search = knowledge_provider.search
    orig_list = knowledge_provider.list_active_documents
    
    def spy_search(question, as_of=None):
        searched_dates.append(as_of)
        return orig_search(question, as_of)
        
    def spy_list(as_of):
        list_active_dates.append(as_of)
        return orig_list(as_of)
        
    knowledge_provider.search = spy_search
    knowledge_provider.list_active_documents = spy_list
    
    orchestrator = WorkflowOrchestrator(
        input_policy=InputPolicy(),
        output_policy=OutputPolicy(),
        knowledge_provider=knowledge_provider,
        model_provider=MockModelProvider(),
        audit_repo=audit_repo,
        review_repo=review_repo
    )
    
    req = WorkflowRequest(
        request_id="req-date-test",
        question="Can I work remotely?",
        requested_at="2026-07-12T00:00:00Z",
        correlation_id="corr-date-test"
    )
    
    try:
        orchestrator.process(req)
        
        assert len(searched_dates) == 1
        assert len(list_active_dates) == 2
        assert searched_dates[0] == "2020-01-01"
        assert all(d == "2020-01-01" for d in list_active_dates)
    finally:
        settings.clock_override = None
        knowledge_provider.search = orig_search
        knowledge_provider.list_active_documents = orig_list
