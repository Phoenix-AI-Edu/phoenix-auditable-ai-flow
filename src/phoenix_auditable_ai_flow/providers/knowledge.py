from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

class KnowledgeProvider(ABC):
    @abstractmethod
    def search(self, question: str, as_of: Optional[str] = None) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def get_document(self, document_id: str) -> Optional[Dict[str, Any]]:
        pass

    @abstractmethod
    def list_active_documents(self, as_of: str) -> List[Dict[str, Any]]:
        pass
