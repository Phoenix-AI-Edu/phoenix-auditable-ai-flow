import json
import uuid
from datetime import datetime
from typing import Optional, List, Dict, Any
from phoenix_auditable_ai_flow.settings import settings
from phoenix_auditable_ai_flow.workflow.models import (
    WorkflowRequest, WorkflowResponse, WorkflowStatus, AnswerType, Citation, PolicyDecision
)
from phoenix_auditable_ai_flow.policies.input_policy import InputPolicy
from phoenix_auditable_ai_flow.policies.output_policy import OutputPolicy
from phoenix_auditable_ai_flow.providers.knowledge import KnowledgeProvider
from phoenix_auditable_ai_flow.providers.model import ModelProvider
from phoenix_auditable_ai_flow.audit.repository import AuditRepository
from phoenix_auditable_ai_flow.audit.models import AuditEvent
from phoenix_auditable_ai_flow.review.repository import ReviewRepository
from phoenix_auditable_ai_flow.review.models import ReviewRecord

class WorkflowOrchestrator:
    def __init__(
        self,
        input_policy: InputPolicy,
        output_policy: OutputPolicy,
        knowledge_provider: KnowledgeProvider,
        model_provider: ModelProvider,
        audit_repo: AuditRepository,
        review_repo: ReviewRepository
    ):
        self.input_policy = input_policy
        self.output_policy = output_policy
        self.knowledge_provider = knowledge_provider
        self.model_provider = model_provider
        self.audit_repo = audit_repo
        self.review_repo = review_repo

    def _log_audit(
        self,
        request: WorkflowRequest,
        status: WorkflowStatus,
        event_type: str,
        policy_reason: Optional[str] = None,
        provider_name: Optional[str] = None,
        doc_ids: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        event = AuditEvent(
            event_id=str(uuid.uuid4()),
            request_id=request.request_id,
            correlation_id=request.correlation_id,
            event_type=event_type,
            occurred_at=datetime.utcnow().isoformat() + "Z",
            workflow_status=status.value,
            policy_reason_code=policy_reason,
            provider_name=provider_name,
            document_ids=doc_ids,
            metadata_json=json.dumps(metadata) if metadata else None
        )
        # Fail-closed is implemented by allowing save() exceptions to bubble up.
        self.audit_repo.save(event)

    def process(self, request: WorkflowRequest, as_of: Optional[str] = None) -> WorkflowResponse:
        # Wrap everything in a try-except to return SYSTEM_ERROR on crash
        try:
            return self._process_internal(request, as_of)
        except Exception as e:
            # We try to log the failure in audit database. If audit repo fails here,
            # we simply let it crash since we are already returning SYSTEM_ERROR.
            try:
                self._log_audit(
                    request=request,
                    status=WorkflowStatus.FAILED,
                    event_type="WORKFLOW_ERROR",
                    policy_reason="SYSTEM_EXCEPTION",
                    metadata={"error_class": e.__class__.__name__}
                )
            except Exception:
                pass
            
            return WorkflowResponse(
                request_id=request.request_id,
                answer_type=AnswerType.SYSTEM_ERROR,
                answer="An internal system error occurred.",
                workflow_status=WorkflowStatus.FAILED,
                audit_correlation_id=request.correlation_id
            )

    def _process_internal(self, request: WorkflowRequest, as_of: Optional[str] = None) -> WorkflowResponse:
        # 1. Log request arrival (Fail-closed)
        self._log_audit(
            request=request,
            status=WorkflowStatus.RECEIVED,
            event_type="REQUEST_RECEIVED",
            metadata={"question_len": len(request.question)}
        )

        # 2. Evaluate Input Policy
        input_decision = self.input_policy.evaluate(request)
        if input_decision.decision == "BLOCK":
            self._log_audit(
                request=request,
                status=WorkflowStatus.INPUT_BLOCKED,
                event_type="INPUT_REJECTED",
                policy_reason=input_decision.reason_code,
                metadata={"reason": input_decision.human_readable_reason}
            )
            return WorkflowResponse(
                request_id=request.request_id,
                answer_type=AnswerType.POLICY_BLOCKED,
                answer=input_decision.human_readable_reason,
                workflow_status=WorkflowStatus.INPUT_BLOCKED,
                audit_correlation_id=request.correlation_id
            )

        # 3. Resolve target date at workflow entry to ensure date consistency
        effective_date = as_of
        if not effective_date:
            if settings.clock_override:
                effective_date = settings.clock_override
            else:
                effective_date = datetime.utcnow().date().isoformat()

        # 4. Retrieve Knowledge
        search_results = self.knowledge_provider.search(request.question, effective_date)
        active_docs = self.knowledge_provider.list_active_documents(effective_date)

        # Check for policy conflict based on metadata domains and standard vs emergency modes
        domain_groups = {}
        for res in search_results:
            domain = res.get("policy_domain")
            if domain:
                domain_groups.setdefault(domain, []).append(res)
                
        has_conflict = False
        conflict_domain = None
        for domain, items in domain_groups.items():
            modes = {item.get("policy_mode") for item in items}
            if "standard" in modes and "emergency_exception" in modes:
                has_conflict = True
                conflict_domain = domain
                break

        if has_conflict:
            review_id = str(uuid.uuid4())
            # Save pending response metadata
            pending_res = {
                "answer_type": AnswerType.SUPPORTED_ANSWER.value,
                "answer": f"Conflict resolution required for policy domain '{conflict_domain}'.",
                "citations": [
                    {
                        "document_id": res["document_id"],
                        "clause_id": res["clause_id"],
                        "document_version": res["document_version"],
                        "effective_date": res["effective_date"],
                        "excerpt_hash": res["excerpt_hash"]
                    } for res in search_results
                ],
                "workflow_status": WorkflowStatus.REVIEW_REQUIRED.value,
                "audit_correlation_id": request.correlation_id
            }

            review_record = ReviewRecord(
                review_id=review_id,
                request_id=request.request_id,
                status="PENDING",
                reason=f"Policy conflict: query matched both standard and emergency exception for domain '{conflict_domain}'.",
                created_at=datetime.utcnow().isoformat() + "Z",
                pending_response=pending_res
            )
            self.review_repo.save(review_record)

            self._log_audit(
                request=request,
                status=WorkflowStatus.REVIEW_REQUIRED,
                event_type="REVIEW_TRIGGERED",
                policy_reason="POLICY_CONFLICT",
                doc_ids=",".join(sorted(list({res["document_id"] for res in search_results}))),
                metadata={"review_id": review_id, "reason": review_record.reason, "conflict_domain": conflict_domain}
            )

            return WorkflowResponse(
                request_id=request.request_id,
                answer_type=AnswerType.REVIEW_REQUIRED,
                answer="A policy conflict was detected. This query requires manual operator review.",
                workflow_status=WorkflowStatus.REVIEW_REQUIRED,
                review_id=review_id,
                audit_correlation_id=request.correlation_id
            )

        # Map to citations
        citations = []
        evidence_texts = []
        for res in search_results:
            citations.append(Citation(
                document_id=res["document_id"],
                clause_id=res["clause_id"],
                document_version=res["document_version"],
                effective_date=res["effective_date"],
                excerpt_hash=res["excerpt_hash"]
            ))
            evidence_texts.append(f"- [{res['document_id']}:{res['clause_id']}] {res['text']}")

        evidence_str = "\n".join(evidence_texts)
        doc_ids_set = {res["document_id"] for res in search_results}
        doc_ids_str = ",".join(sorted(list(doc_ids_set))) if doc_ids_set else None

        # Safely log metadata summary of search outcome without sensitive text
        exclusion_counts = {}
        if hasattr(search_results, "exclusions"):
            for exc in search_results.exclusions:
                code = exc["reason_code"]
                exclusion_counts[code] = exclusion_counts.get(code, 0) + 1

        search_metadata = {
            "citations_count": len(citations),
            "query_scope": getattr(search_results, "query_scope", "unspecified"),
            "target_validity": getattr(search_results, "target_validity", "current"),
            "detected_years": getattr(search_results, "detected_years", []),
            "qualifier_matches": getattr(search_results, "qualifier_matches", []),
            "exclusion_counts": exclusion_counts
        }

        self._log_audit(
            request=request,
            status=WorkflowStatus.KNOWLEDGE_RETRIEVED,
            event_type="KNOWLEDGE_RETRIEVED",
            doc_ids=doc_ids_str,
            metadata=search_metadata
        )

        # 4. Model Generation (Mock)
        # Use context dictionary to pass settings or overrides
        context = {"timeout": settings.mock_provider_timeout}
        model_name = "MockModelProvider"
        answer = self.model_provider.generate(request.question, evidence_str, context)

        self._log_audit(
            request=request,
            status=WorkflowStatus.MODEL_COMPLETED,
            event_type="MODEL_GENERATION_COMPLETED",
            provider_name=model_name,
            doc_ids=doc_ids_str
        )

        # 5. Output Policy Check
        output_target = {
            "answer": answer,
            "citations": citations,
            "active_documents": active_docs
        }
        output_decision = self.output_policy.evaluate(output_target)

        if output_decision.decision == "BLOCK":
            if output_decision.requires_review:
                review_id = str(uuid.uuid4())
                pending_res = {
                    "answer_type": AnswerType.SUPPORTED_ANSWER.value,
                    "answer": answer,
                    "citations": [c.model_dump() for c in citations],
                    "workflow_status": WorkflowStatus.REVIEW_REQUIRED.value,
                    "audit_correlation_id": request.correlation_id
                }

                review_record = ReviewRecord(
                    review_id=review_id,
                    request_id=request.request_id,
                    status="PENDING",
                    reason=f"Output policy filter triggered review: {output_decision.reason_code}",
                    created_at=datetime.utcnow().isoformat() + "Z",
                    pending_response=pending_res
                )
                self.review_repo.save(review_record)

                self._log_audit(
                    request=request,
                    status=WorkflowStatus.REVIEW_REQUIRED,
                    event_type="REVIEW_TRIGGERED",
                    policy_reason=output_decision.reason_code,
                    doc_ids=doc_ids_str,
                    metadata={"review_id": review_id, "reason": output_decision.human_readable_reason}
                )

                return WorkflowResponse(
                    request_id=request.request_id,
                    answer_type=AnswerType.REVIEW_REQUIRED,
                    answer="An output check condition requires operator verification.",
                    workflow_status=WorkflowStatus.REVIEW_REQUIRED,
                    review_id=review_id,
                    audit_correlation_id=request.correlation_id
                )
            else:
                self._log_audit(
                    request=request,
                    status=WorkflowStatus.FAILED,
                    event_type="OUTPUT_REJECTED",
                    policy_reason=output_decision.reason_code,
                    doc_ids=doc_ids_str,
                    metadata={"reason": output_decision.human_readable_reason}
                )
                return WorkflowResponse(
                    request_id=request.request_id,
                    answer_type=AnswerType.POLICY_BLOCKED,
                    answer=output_decision.human_readable_reason,
                    workflow_status=WorkflowStatus.FAILED,
                    audit_correlation_id=request.correlation_id
                )

        # 6. Final Approval & Return
        self._log_audit(
            request=request,
            status=WorkflowStatus.OUTPUT_APPROVED,
            event_type="OUTPUT_APPROVED",
            doc_ids=doc_ids_str
        )

        # Determine answer type based on citations
        ans_type = AnswerType.SUPPORTED_ANSWER if citations else AnswerType.INSUFFICIENT_EVIDENCE

        return WorkflowResponse(
            request_id=request.request_id,
            answer_type=ans_type,
            answer=answer,
            citations=citations,
            workflow_status=WorkflowStatus.OUTPUT_APPROVED,
            audit_correlation_id=request.correlation_id
        )
