import time
from typing import Dict, Any
from phoenix_auditable_ai_flow.providers.model import ModelProvider
from phoenix_auditable_ai_flow.settings import settings

class MockModelProvider(ModelProvider):
    def generate(self, question: str, evidence: str, context: Dict[str, Any] = None) -> str:
        # Simulate configured timeout
        timeout = settings.mock_provider_timeout
        if context and "timeout" in context:
            timeout = context["timeout"]
        elif "timeout" in question.lower():
            timeout = 1.0

        if timeout > 0:
            time.sleep(timeout)

        # Simulate exception/failures based on question
        if "simulate failure" in question.lower():
            raise RuntimeError("Simulated model generation failure.")

        # Simulate API key leak
        if "api key" in question.lower():
            return "Here is your key: sk-abcdefghijklmnopqrstuvwxyz123456"

        # Simulate path leak
        if "path" in question.lower():
            return "Checking path: C:\\Users\\m1016\\Documents\\secret.txt"

        # Simulate bad formatting
        if "bad format" in question.lower():
            return "This is a response that violates format requirements."

        # Simulate missing citation scenario
        if "simulate missing citation" in question.lower():
            return "This is a hallucinated response about remote work policy."

        if "no citation" in question.lower() or not evidence.strip():
            return ""

        # Deterministic generation based on evidence
        # In a mock-first design, we parse the evidence clauses and synthesize a summary response.
        lines = [line.strip() for line in evidence.split("\n") if line.strip()]
        clauses_summary = []
        for line in lines:
            if line.startswith("- ["):
                # Format: "- [DOC-001:CLAUSE-A] text"
                parts = line.split("] ", 1)
                if len(parts) == 2:
                    ref = parts[0].replace("- [", "")
                    content = parts[1]
                    clauses_summary.append(f"According to {ref}, {content.lower()}")

        if not clauses_summary:
            return "Based on the available evidence, no matching policies were found to answer your question."

        return " ".join(clauses_summary)
