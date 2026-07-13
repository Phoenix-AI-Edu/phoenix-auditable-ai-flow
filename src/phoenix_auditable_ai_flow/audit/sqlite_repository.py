import sqlite3
import json
from typing import List, Optional
from phoenix_auditable_ai_flow.audit.models import AuditEvent
from phoenix_auditable_ai_flow.audit.repository import AuditRepository
from phoenix_auditable_ai_flow.audit.redaction import redact_text

class SqliteAuditRepository(AuditRepository):
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._initialize_db()

    def _initialize_db(self):
        # Allow errors to propagate during initialization if needed
        conn = sqlite3.connect(self.db_path)
        try:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS audit_events (
                    event_id TEXT PRIMARY KEY,
                    request_id TEXT NOT NULL,
                    correlation_id TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    occurred_at TEXT NOT NULL,
                    workflow_status TEXT NOT NULL,
                    policy_reason_code TEXT,
                    provider_name TEXT,
                    document_ids TEXT,
                    metadata_json TEXT
                )
            """)
            conn.commit()
        finally:
            conn.close()

    def save(self, event: AuditEvent) -> None:
        self._initialize_db()
        # Fail-closed: Let exceptions bubble up.
        # Apply redaction upon writing.
        redacted_meta = redact_text(event.metadata_json or "")
        
        conn = sqlite3.connect(self.db_path)
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO audit_events (
                    event_id, request_id, correlation_id, event_type, occurred_at, 
                    workflow_status, policy_reason_code, provider_name, document_ids, metadata_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                event.event_id,
                event.request_id,
                event.correlation_id,
                event.event_type,
                event.occurred_at,
                event.workflow_status,
                event.policy_reason_code,
                event.provider_name,
                event.document_ids,
                redacted_meta
            ))
            conn.commit()
        finally:
            conn.close()

    def find_by_request_id(self, request_id: str) -> List[AuditEvent]:
        self._initialize_db()
        conn = sqlite3.connect(self.db_path)
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT event_id, request_id, correlation_id, event_type, occurred_at, 
                       workflow_status, policy_reason_code, provider_name, document_ids, metadata_json
                FROM audit_events
                WHERE request_id = ?
                ORDER BY occurred_at ASC
            """, (request_id,))
            rows = cursor.fetchall()
        finally:
            conn.close()

        events = []
        for r in rows:
            # Re-apply redaction upon reading as a secondary defense layer
            redacted_meta = redact_text(r[9] or "")
            events.append(AuditEvent(
                event_id=r[0],
                request_id=r[1],
                correlation_id=r[2],
                event_type=r[3],
                occurred_at=r[4],
                workflow_status=r[5],
                policy_reason_code=r[6],
                provider_name=r[7],
                document_ids=r[8],
                metadata_json=redacted_meta
            ))
        return events
