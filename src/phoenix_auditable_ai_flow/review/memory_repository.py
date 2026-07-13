from typing import List, Optional, Dict
from phoenix_auditable_ai_flow.review.models import ReviewRecord
from phoenix_auditable_ai_flow.review.repository import ReviewRepository

class MemoryReviewRepository(ReviewRepository):
    def __init__(self):
        self.records: Dict[str, ReviewRecord] = {}

    def save(self, record: ReviewRecord) -> None:
        self.records[record.review_id] = record

    def find_by_id(self, review_id: str) -> Optional[ReviewRecord]:
        return self.records.get(review_id)

    def find_pending(self) -> List[ReviewRecord]:
        return [r for r in self.records.values() if r.status == "PENDING"]
