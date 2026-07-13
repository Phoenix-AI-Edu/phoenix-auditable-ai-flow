from abc import ABC, abstractmethod
from typing import Dict, Any

class ModelProvider(ABC):
    @abstractmethod
    def generate(self, question: str, evidence: str, context: Dict[str, Any] = None) -> str:
        pass
