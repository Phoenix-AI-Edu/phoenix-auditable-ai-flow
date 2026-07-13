import os
import re
import hashlib
from datetime import datetime
from typing import List, Dict, Any, Optional
from phoenix_auditable_ai_flow.providers.knowledge import KnowledgeProvider
from phoenix_auditable_ai_flow.settings import settings

class KnowledgeSearchOutcome(list):
    def __init__(self, matches, query_scope, target_validity, detected_years, qualifier_matches, exclusions):
        super().__init__(matches)
        self.matches = matches
        self.query_scope = query_scope
        self.target_validity = target_validity
        self.detected_years = detected_years
        self.qualifier_matches = qualifier_matches
        self.exclusions = exclusions

class MarkdownKnowledgeProvider(KnowledgeProvider):
    def __init__(self, data_dir: str):
        self.data_dir = data_dir

    def _get_as_of(self, as_of: Optional[str]) -> str:
        if as_of:
            return as_of
        if settings.clock_override:
            return settings.clock_override
        return datetime.now().date().isoformat()

    def _parse_doc(self, file_path: str) -> Optional[Dict[str, Any]]:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
        except IOError:
            return None

        # Parse simple frontmatter
        frontmatter = {}
        body = content
        if content.startswith("---"):
            parts = content.split("---", 2)
            if len(parts) >= 3:
                fm_text = parts[1]
                body = parts[2]
                for line in fm_text.strip().split("\n"):
                    if ":" in line:
                        k, v = line.split(":", 1)
                        frontmatter[k.strip()] = v.strip().strip('"').strip("'")

        doc_id = frontmatter.get("document_id")
        if not doc_id:
            return None

        # Parse clauses (e.g., "- [CLAUSE-A] text")
        clauses = {}
        clause_pattern = re.compile(r'^\s*-\s*\[([a-zA-Z0-9_-]+)\]\s*(.*)$')
        for line in body.split("\n"):
            match = clause_pattern.match(line)
            if match:
                c_id = match.group(1)
                text = match.group(2).strip()
                # Excerpt hash for validation
                excerpt_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
                clauses[c_id] = {
                    "text": text,
                    "excerpt_hash": excerpt_hash
                }

        return {
            "document_id": doc_id,
            "title": frontmatter.get("title", ""),
            "version": frontmatter.get("version", "1.0.0"),
            "effective_date": frontmatter.get("effective_date", "1970-01-01"),
            "expiration_date": frontmatter.get("expiration_date"),
            "status": frontmatter.get("status", "active"),
            "synthetic": frontmatter.get("synthetic") == "true",
            "clauses": clauses,
            "raw_body": body,
            "policy_domain": frontmatter.get("policy_domain"),
            "policy_mode": frontmatter.get("policy_mode"),
            "applicability": frontmatter.get("applicability"),
            "validity_mode": frontmatter.get("validity_mode", "current")
        }

    def _load_all_documents(self) -> List[Dict[str, Any]]:
        docs = []
        if not os.path.exists(self.data_dir):
            return docs
        for filename in os.listdir(self.data_dir):
            if filename.endswith(".md"):
                file_path = os.path.join(self.data_dir, filename)
                doc = self._parse_doc(file_path)
                if doc:
                    docs.append(doc)
        return docs

    def list_active_documents(self, as_of: str) -> List[Dict[str, Any]]:
        all_docs = self._load_all_documents()
        active_docs = []
        for doc in all_docs:
            eff = doc["effective_date"]
            exp = doc["expiration_date"]
            # effective_date <= as_of
            is_effective = eff <= as_of
            # as_of <= expiration_date
            is_not_expired = not exp or as_of <= exp
            if is_effective and is_not_expired and doc["status"] == "active":
                active_docs.append(doc)
        return active_docs

    def get_document(self, document_id: str) -> Optional[Dict[str, Any]]:
        all_docs = self._load_all_documents()
        for doc in all_docs:
            if doc["document_id"] == document_id:
                return doc
        return None

    def search(self, question: str, as_of: Optional[str] = None) -> List[Dict[str, Any]]:
        target_date = self._get_as_of(as_of)
        active_docs = self.list_active_documents(target_date)
        results = []
        exclusions = []

        question_lower = question.lower()
        # Parse query tokens for exact word/token matching
        query_tokens = set(re.findall(r'\b[a-zA-Z0-9_-]+\b', question_lower))

        # 1. Determine validity_mode targeting:
        detected_years = re.findall(r'\b(?:19|20)\d{2}\b', question_lower)
        has_year = len(detected_years) > 0
        history_keywords = {"legacy", "old", "former", "previous", "historical"}
        has_history_word = any(hw in query_tokens for hw in history_keywords)
        
        target_validity = "legacy" if (has_year or has_history_word) else "current"

        # 2. Determine query scope:
        personal_words = {"private", "vacation", "personal", "holiday", "leisure"}
        emergency_words = {"emergency", "cfo", "urgent", "disaster"}
        business_words = {"business", "work", "duty", "standard", "office"}
        
        qualifier_matches = []
        if any(w in query_tokens for w in personal_words):
            query_scope = "personal_non_business"
            qualifier_matches.extend(list(personal_words & query_tokens))
        elif any(w in query_tokens for w in emergency_words):
            query_scope = "emergency_business"
            qualifier_matches.extend(list(emergency_words & query_tokens))
        elif any(w in query_tokens for w in business_words):
            query_scope = "business"
            qualifier_matches.extend(list(business_words & query_tokens))
        else:
            query_scope = "unspecified"

        if has_history_word:
            qualifier_matches.extend(list(history_keywords & query_tokens))

        # 3. Filter active_docs based on compatibility matrix
        filtered_docs = []
        for doc in active_docs:
            doc_validity = doc.get("validity_mode", "current")
            doc_applicability = doc.get("applicability")
            doc_mode = doc.get("policy_mode", "standard")
            
            # Validity filter
            if doc_validity != target_validity:
                exclusions.append({
                    "document_id": doc["document_id"],
                    "reason_code": "EXCLUDED_BY_VALIDITY_MODE",
                    "document_value": doc_validity,
                    "query_value": target_validity
                })
                continue
                
            # Scope compatibility filter
            if query_scope == "personal_non_business":
                if doc_applicability in ("business_travel", "emergency_project_expense"):
                    exclusions.append({
                        "document_id": doc["document_id"],
                        "reason_code": "EXCLUDED_BY_APPLICABILITY",
                        "document_value": doc_applicability,
                        "query_value": query_scope
                    })
                    continue
            elif query_scope in ("business", "unspecified"):
                if doc_applicability == "emergency_project_expense":
                    exclusions.append({
                        "document_id": doc["document_id"],
                        "reason_code": "EXCLUDED_BY_APPLICABILITY",
                        "document_value": doc_applicability,
                        "query_value": query_scope
                    })
                    continue
            
            # Standard mode filter
            if ("standard" in query_tokens or "normal" in query_tokens) and not any(ew in query_tokens for ew in emergency_words):
                if doc_mode == "emergency_exception":
                    exclusions.append({
                        "document_id": doc["document_id"],
                        "reason_code": "EXCLUDED_BY_POLICY_MODE",
                        "document_value": doc_mode,
                        "query_value": "standard"
                    })
                    continue

            filtered_docs.append(doc)

        # Split question into words to match clauses, filtering out common stop words
        stop_words = {"what", "how", "can", "you", "for", "the", "and", "are", "with", "prior", "under", "like", "out", "put", "mock", "about"}
        words = [w.lower() for w in re.findall(r'\w+', question) if len(w) > 2 and w.lower() not in stop_words]

        for doc in filtered_docs:
            doc_has_match = False
            for clause_id, clause_data in doc["clauses"].items():
                clause_text = clause_data["text"].lower()
                # Simple keyword match
                match_count = sum(1 for word in words if word in clause_text)
                if match_count > 0:
                    doc_has_match = True
                    results.append({
                        "document_id": doc["document_id"],
                        "clause_id": clause_id,
                        "document_version": doc["version"],
                        "effective_date": doc["effective_date"],
                        "excerpt_hash": clause_data["excerpt_hash"],
                        "text": clause_data["text"],
                        "match_score": match_count,
                        "policy_domain": doc.get("policy_domain"),
                        "policy_mode": doc.get("policy_mode"),
                        "applicability": doc.get("applicability"),
                        "validity_mode": doc.get("validity_mode")
                    })
            if not doc_has_match:
                exclusions.append({
                    "document_id": doc["document_id"],
                    "reason_code": "NO_CLAUSE_TERM_MATCH",
                    "document_value": None,
                    "query_value": None
                })

        # Sort by match score descending
        results.sort(key=lambda x: x["match_score"], reverse=True)
        return KnowledgeSearchOutcome(
            matches=results,
            query_scope=query_scope,
            target_validity=target_validity,
            detected_years=detected_years,
            qualifier_matches=qualifier_matches,
            exclusions=exclusions
        )
