from abc import ABC, abstractmethod
from typing import Any
from phoenix_auditable_ai_flow.workflow.models import PolicyDecision

class BasePolicy(ABC):
    @abstractmethod
    def evaluate(self, target: Any) -> PolicyDecision:
        pass
