from abc import ABC, abstractmethod
from typing import List, Optional
from phoenix_auditable_ai_flow.audit.models import AuditEvent

class AuditRepository(ABC):
    @abstractmethod
    def save(self, event: AuditEvent) -> None:
        pass

    @abstractmethod
    def find_by_request_id(self, request_id: str) -> List[AuditEvent]:
        pass
