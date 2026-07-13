from abc import ABC, abstractmethod
from typing import List, Optional
from phoenix_auditable_ai_flow.review.models import ReviewRecord

class ReviewRepository(ABC):
    @abstractmethod
    def save(self, record: ReviewRecord) -> None:
        pass

    @abstractmethod
    def find_by_id(self, review_id: str) -> Optional[ReviewRecord]:
        pass

    @abstractmethod
    def find_pending(self) -> List[ReviewRecord]:
        pass
