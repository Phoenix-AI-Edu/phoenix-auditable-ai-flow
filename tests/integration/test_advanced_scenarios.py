import os
import json
import time
import pytest
import threading
import urllib.request
import urllib.error
from phoenix_auditable_ai_flow.api.app import app, DB_PATH
from phoenix_auditable_ai_flow.workflow.models import WorkflowStatus

def make_request(method, url, json_data=None, headers=None):
    req_headers = {"Content-Type": "application/json"}
    if headers:
        req_headers.update(headers)
    
    data = None
    if json_data is not None:
        data = json.dumps(json_data).encode("utf-8")
        
    req = urllib.request.Request(url, data=data, headers=req_headers, method=method)
    try:
        with urllib.request.urlopen(req) as response:
            return response.status, json.loads(response.read().decode("utf-8")), response.headers
    except urllib.error.HTTPError as e:
        try:
            body = json.loads(e.read().decode("utf-8"))
        except Exception:
            body = e.read().decode("utf-8")
        return e.code, body, e.headers

@pytest.fixture(scope="module")
def server():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        
    import uvicorn
    config = uvicorn.Config(app, host="127.0.0.1", port=8091, log_level="error")
    server = uvicorn.Server(config)
    
    thread = threading.Thread(target=server.run)
    thread.daemon = True
    thread.start()
    
    # Wait for server to boot
    time.sleep(0.5)
    
    yield "http://127.0.0.1:8091"
    
    server.should_exit = True
    thread.join(timeout=2.0)
    
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

def test_duplicate_review_decision(server):
    # Trigger a conflict
    status_code, data, _ = make_request("POST", f"{server}/v1/questions", {
        "question": "What is travel reimbursement under emergency CFO authorization?",
        "correlation_id": "advanced-1"
    })
    assert status_code == 200
    review_id = data["review_id"]

    # First approve
    app_status, app_data, _ = make_request("POST", f"{server}/v1/reviews/{review_id}/approve")
    assert app_status == 200
    assert app_data["workflow_status"] == WorkflowStatus.REVIEW_APPROVED.value

    # Second approve should fail with 400
    app_status2, app_data2, _ = make_request("POST", f"{server}/v1/reviews/{review_id}/approve")
    assert app_status2 == 400
    assert "already resolved" in app_data2["detail"]

    # Reject should also fail with 400
    rej_status, rej_data, _ = make_request("POST", f"{server}/v1/reviews/{review_id}/reject")
    assert rej_status == 400

def test_review_not_found(server):
    status_code, data, _ = make_request("POST", f"{server}/v1/reviews/non-existent-id/approve")
    assert status_code == 404
    assert "not found" in data["detail"]

def test_supported_answer_without_citation(server):
    # Trigger missing citation output check using bad question
    status_code, data, _ = make_request("POST", f"{server}/v1/questions", {
        "question": "simulate missing citation policy",
        "correlation_id": "advanced-2"
    })
    assert status_code == 200
    assert data["workflow_status"] == WorkflowStatus.REVIEW_REQUIRED.value
    assert data["review_id"] is not None

def test_approve_audit_failure_rollback(server):
    status_code, data, _ = make_request("POST", f"{server}/v1/questions", {
        "question": "What is travel reimbursement under emergency CFO authorization?",
        "correlation_id": "rollback-1"
    })
    assert status_code == 200
    review_id = data["review_id"]
    assert review_id is not None

    from phoenix_auditable_ai_flow.api.app import audit_repo, review_repo
    import sqlite3

    original_save = audit_repo.save
    try:
        def mock_save(event):
            if event.event_type == "REVIEW_RESOLVED":
                raise sqlite3.OperationalError("Simulated write failure with path C:\\Users\\secret.txt, email support@northstar.example, token sk-123456")
            original_save(event)

        audit_repo.save = mock_save

        app_status, app_data, _ = make_request("POST", f"{server}/v1/reviews/{review_id}/approve")
        assert app_status == 500
        assert app_data["error_code"] == "REVIEW_AUDIT_FAILED"
        assert app_data["message"] == "Review decision was not committed. The review remains pending."
        # Verify no sensitive leakage
        res_str = str(app_data)
        assert "C:\\Users\\" not in res_str
        assert "support@northstar.example" not in res_str
        assert "sk-12" not in res_str

        record = review_repo.find_by_id(review_id)
        assert record is not None
        assert record.status == "PENDING"
    finally:
        audit_repo.save = original_save

def test_reject_audit_failure_rollback(server):
    status_code, data, _ = make_request("POST", f"{server}/v1/questions", {
        "question": "What is travel reimbursement under emergency CFO authorization?",
        "correlation_id": "rollback-2"
    })
    assert status_code == 200
    review_id = data["review_id"]
    assert review_id is not None

    from phoenix_auditable_ai_flow.api.app import audit_repo, review_repo
    import sqlite3

    original_save = audit_repo.save
    try:
        def mock_save(event):
            if event.event_type == "REVIEW_RESOLVED":
                raise sqlite3.OperationalError("Simulated write failure with path C:\\Users\\secret.txt, email support@northstar.example, token sk-123456")
            original_save(event)

        audit_repo.save = mock_save

        app_status, app_data, _ = make_request("POST", f"{server}/v1/reviews/{review_id}/reject")
        assert app_status == 500
        assert app_data["error_code"] == "REVIEW_AUDIT_FAILED"
        assert app_data["message"] == "Review decision was not committed. The review remains pending."
        res_str = str(app_data)
        assert "C:\\Users\\" not in res_str
        assert "support@northstar.example" not in res_str
        assert "sk-12" not in res_str

        record = review_repo.find_by_id(review_id)
        assert record is not None
        assert record.status == "PENDING"
    finally:
        audit_repo.save = original_save

def test_approve_rollback_failure_double_fault(server):
    status_code, data, _ = make_request("POST", f"{server}/v1/questions", {
        "question": "What is travel reimbursement under emergency CFO authorization?",
        "correlation_id": "rollback-3"
    })
    review_id = data["review_id"]

    from phoenix_auditable_ai_flow.api.app import audit_repo, review_repo
    import sqlite3

    original_audit_save = audit_repo.save
    original_review_save = review_repo.save
    try:
        def mock_audit_save(event):
            if event.event_type == "REVIEW_RESOLVED":
                raise sqlite3.OperationalError("Audit save failure with path C:\\Users\\secret.txt, email support@northstar.example, token sk-123456")
            original_audit_save(event)

        def mock_review_save(rec):
            # Fail during rollback save
            if rec.status == "PENDING":
                raise RuntimeError("Rollback save failure with path C:\\Users\\secret.txt, email support@northstar.example, token sk-123456")
            original_review_save(rec)

        audit_repo.save = mock_audit_save
        review_repo.save = mock_review_save

        app_status, app_data, _ = make_request("POST", f"{server}/v1/reviews/{review_id}/approve")
        assert app_status == 500
        assert app_data["error_code"] == "REVIEW_TRANSACTION_UNRECOVERABLE"
        assert app_data["message"] == "The review transaction could not be completed safely."
        res_str = str(app_data)
        assert "C:\\Users\\" not in res_str
        assert "support@northstar.example" not in res_str
        assert "sk-12" not in res_str
    finally:
        audit_repo.save = original_audit_save
        review_repo.save = original_review_save

def test_reject_rollback_failure_double_fault(server):
    status_code, data, _ = make_request("POST", f"{server}/v1/questions", {
        "question": "What is travel reimbursement under emergency CFO authorization?",
        "correlation_id": "rollback-4"
    })
    review_id = data["review_id"]

    from phoenix_auditable_ai_flow.api.app import audit_repo, review_repo
    import sqlite3

    original_audit_save = audit_repo.save
    original_review_save = review_repo.save
    try:
        def mock_audit_save(event):
            if event.event_type == "REVIEW_RESOLVED":
                raise sqlite3.OperationalError("Audit save failure with path C:\\Users\\secret.txt, email support@northstar.example, token sk-123456")
            original_audit_save(event)

        def mock_review_save(rec):
            if rec.status == "PENDING":
                raise RuntimeError("Rollback save failure with path C:\\Users\\secret.txt, email support@northstar.example, token sk-123456")
            original_review_save(rec)

        audit_repo.save = mock_audit_save
        review_repo.save = mock_review_save

        app_status, app_data, _ = make_request("POST", f"{server}/v1/reviews/{review_id}/reject")
        assert app_status == 500
        assert app_data["error_code"] == "REVIEW_TRANSACTION_UNRECOVERABLE"
        assert app_data["message"] == "The review transaction could not be completed safely."
        res_str = str(app_data)
        assert "C:\\Users\\" not in res_str
        assert "support@northstar.example" not in res_str
        assert "sk-12" not in res_str
    finally:
        audit_repo.save = original_audit_save
        review_repo.save = original_review_save
