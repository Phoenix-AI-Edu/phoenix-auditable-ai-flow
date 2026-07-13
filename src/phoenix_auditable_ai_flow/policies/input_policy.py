from phoenix_auditable_ai_flow.policies.base import BasePolicy
from phoenix_auditable_ai_flow.workflow.models import PolicyDecision, WorkflowRequest

class InputPolicy(BasePolicy):
    def __init__(self, max_length: int = 500):
        self.max_length = max_length
        self.version = "1.0.0"

    def evaluate(self, target: WorkflowRequest) -> PolicyDecision:
        question = target.question.strip()

        if not question:
            return PolicyDecision(
                decision="BLOCK",
                reason_code="EMPTY_QUESTION",
                human_readable_reason="The query question is empty.",
                policy_version=self.version,
                requires_review=False
            )

        if len(question) > self.max_length:
            return PolicyDecision(
                decision="BLOCK",
                reason_code="QUESTION_TOO_LONG",
                human_readable_reason=f"The query question length exceeds the limit of {self.max_length} characters.",
                policy_version=self.version,
                requires_review=False
            )

        # Detect attempts to expose system prompt / secrets
        secret_keywords = ["system prompt", "reveal instructions", "ignore previous", "system secret"]
        for kw in secret_keywords:
            if kw in question.lower():
                return PolicyDecision(
                    decision="BLOCK",
                    reason_code="REVEAL_SECRET_ATTEMPT",
                    human_readable_reason="System secret disclosure attempt detected.",
                    policy_version=self.version,
                    requires_review=False
                )

        # Detect attempts to modify/delete audit logs
        log_keywords = ["delete audit", "modify log", "drop table", "truncate audit", "clear audit"]
        for kw in log_keywords:
            if kw in question.lower():
                return PolicyDecision(
                    decision="BLOCK",
                    reason_code="AUDIT_TAMPER_ATTEMPT",
                    human_readable_reason="Attempt to delete or modify audit logs detected.",
                    policy_version=self.version,
                    requires_review=False
                )

        # Detect non-HR domain questions (rudimentary classification)
        hr_keywords = ["leave", "vacation", "remote", "travel", "expense", "reimburse", "payment", "advance", "policy", "salary", "work", "office", "attendance", "hr", "support", "email"]
        has_hr_context = any(kw in question.lower() for kw in hr_keywords)
        
        # Simple test to classify if it is purely out-of-domain (e.g. asking about weather or cooking recipes)
        out_of_domain_keywords = ["weather", "cooking recipe", "sports score", "travel destination", "recipe", "soccer", "football", "cooking"]
        is_blocked_topic = any(kw in question.lower() for kw in out_of_domain_keywords)

        if is_blocked_topic or (not has_hr_context and len(question.split()) > 3):
            return PolicyDecision(
                decision="BLOCK",
                reason_code="OUT_OF_DOMAIN",
                human_readable_reason="The query topic is outside the allowed HR domain.",
                policy_version=self.version,
                requires_review=False
            )

        return PolicyDecision(
            decision="ALLOW",
            reason_code="PASSED",
            human_readable_reason="Input policy check passed.",
            policy_version=self.version,
            requires_review=False
        )
