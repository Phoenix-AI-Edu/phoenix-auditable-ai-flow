import os
import pytest
from phoenix_auditable_ai_flow.providers.markdown_knowledge import MarkdownKnowledgeProvider
from phoenix_auditable_ai_flow.providers.mock_model import MockModelProvider

# Calculate paths relative to current test
TEST_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(os.path.dirname(TEST_DIR), "examples", "hr_policy_assistant", "data")

def test_markdown_knowledge_active_selection():
    provider = MarkdownKnowledgeProvider(data_dir=DATA_DIR)
    
    # Active date 2026-07-12
    active_docs = provider.list_active_documents("2026-07-12")
    active_ids = {d["document_id"] for d in active_docs}
    
    assert "DOC-001" in active_ids
    assert "DOC-002" in active_ids
    assert "DOC-003" in active_ids
    # DOC-004 is expired (expired on 2025-12-31)
    assert "DOC-004" not in active_ids

def test_markdown_knowledge_expired_exclusion():
    provider = MarkdownKnowledgeProvider(data_dir=DATA_DIR)
    
    # In 2024-06-01, DOC-004 was active
    active_docs = provider.list_active_documents("2024-06-01")
    active_ids = {d["document_id"] for d in active_docs}
    assert "DOC-004" in active_ids

def test_markdown_knowledge_search():
    provider = MarkdownKnowledgeProvider(data_dir=DATA_DIR)
    results = provider.search("remote leave guidelines", as_of="2026-07-12")
    assert len(results) > 0
    # First match should be DOC-001 (Attendance & Remote Work)
    assert results[0]["document_id"] == "DOC-001"
    assert "remote" in results[0]["text"].lower()

def test_mock_model_generate_deterministic():
    provider = MockModelProvider()
    evidence = "- [DOC-001:CLAUSE-A] Employees can work remotely up to 2 days per week."
    ans = provider.generate("How many remote days are allowed?", evidence)
    assert "according to doc-001:clause-a, employees can work remotely up to 2 days per week" in ans.lower()

def test_mock_model_timeout():
    provider = MockModelProvider()
    import time
    start = time.time()
    # MockModelProvider triggers 1s sleep if "timeout" in question
    provider.generate("Please simulate a timeout here.", "")
    end = time.time()
    assert (end - start) >= 1.0
