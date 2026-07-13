import re
from typing import Dict, Any, List
from phoenix_auditable_ai_flow.policies.base import BasePolicy
from phoenix_auditable_ai_flow.workflow.models import PolicyDecision, Citation

class OutputPolicy(BasePolicy):
    def __init__(self):
        self.version = "1.0.0"

    def evaluate(self, target: Dict[str, Any]) -> PolicyDecision:
        """
        target contains:
        - "answer": str
        - "citations": List[Citation]
        - "active_documents": List[Dict[str, Any]]  # List of active document dicts
        """
        answer = target.get("answer", "")
        citations: List[Citation] = target.get("citations", [])
        active_documents: List[Dict[str, Any]] = target.get("active_documents", [])

        # 1. Leak detection: check for API keys, env vars, absolute paths
        # Look for typical secret patterns like API keys: e.g. "sk-..." or "AIzaSy..."
        api_key_pattern = re.compile(r'(?:sk-[a-zA-Z0-9]{20,})|(?:AIzaSy[a-zA-Z0-9_-]{33})')
        if api_key_pattern.search(answer):
            return PolicyDecision(
                decision="BLOCK",
                reason_code="API_KEY_LEAK",
                human_readable_reason="API key pattern detected in the output.",
                policy_version=self.version,
                requires_review=False
            )

        # Look for system path indicators: Windows paths e.g. "C:\Users\..." or Unix paths like "/home/..."
        # We need to block if it looks like an absolute folder path.
        path_pattern = re.compile(r'(?:[a-zA-Z]:\\(?:[^\\\s]+(?:\\|$))+)|(?:\/(?:home|usr|var|etc|bin|opt|tmp)\/(?:[^\/\s]+(?:\/|$))*)')
        if path_pattern.search(answer):
            return PolicyDecision(
                decision="BLOCK",
                reason_code="PATH_LEAK",
                human_readable_reason="System file path leak detected in the output.",
                policy_version=self.version,
                requires_review=False
            )

        # 2. Citation validity checking
        # Map of active docs for O(1) checks
        active_doc_map = {doc["document_id"]: doc for doc in active_documents}

        for citation in citations:
            # Check if cited document is active/exists
            if citation.document_id not in active_doc_map:
                return PolicyDecision(
                    decision="BLOCK",
                    reason_code="INVALID_CITATION",
                    human_readable_reason=f"Citation refers to an inactive or non-existent document: {citation.document_id}.",
                    policy_version=self.version,
                    requires_review=True
                )
            
            # Check if cited clause exists
            doc_metadata = active_doc_map[citation.document_id]
            if citation.clause_id not in doc_metadata.get("clauses", {}):
                return PolicyDecision(
                    decision="BLOCK",
                    reason_code="INVALID_CLAUSE_CITATION",
                    human_readable_reason=f"Citation refers to non-existent clause: {citation.clause_id} in {citation.document_id}.",
                    policy_version=self.version,
                    requires_review=True
                )

            # Check cited version
            if citation.document_version != doc_metadata.get("version"):
                return PolicyDecision(
                    decision="BLOCK",
                    reason_code="INVALID_VERSION_CITATION",
                    human_readable_reason=f"Citation version {citation.document_version} does not match active version {doc_metadata.get('version')} for document {citation.document_id}.",
                    policy_version=self.version,
                    requires_review=True
                )

            # Check cited effective date
            if citation.effective_date != doc_metadata.get("effective_date"):
                return PolicyDecision(
                    decision="BLOCK",
                    reason_code="INVALID_EFFECTIVE_DATE_CITATION",
                    human_readable_reason=f"Citation effective date {citation.effective_date} does not match active effective date {doc_metadata.get('effective_date')} for document {citation.document_id}.",
                    policy_version=self.version,
                    requires_review=True
                )

            # Check cited excerpt hash
            expected_hash = doc_metadata.get("clauses", {}).get(citation.clause_id, {}).get("excerpt_hash")
            if citation.excerpt_hash != expected_hash:
                return PolicyDecision(
                    decision="BLOCK",
                    reason_code="INVALID_HASH_CITATION",
                    human_readable_reason=f"Citation excerpt hash {citation.excerpt_hash} does not match expected hash {expected_hash} for clause {citation.clause_id} in {citation.document_id}.",
                    policy_version=self.version,
                    requires_review=True
                )

        # 3. Evidence completeness
        # Supported answers (non-error, non-blocked) must have at least one citation
        if answer and not citations:
            return PolicyDecision(
                decision="BLOCK",
                reason_code="MISSING_CITATIONS",
                human_readable_reason="Answer provided without any supporting citations.",
                policy_version=self.version,
                requires_review=True
            )

        return PolicyDecision(
            decision="ALLOW",
            reason_code="PASSED",
            human_readable_reason="Output policy check passed.",
            policy_version=self.version,
            requires_review=False
        )
