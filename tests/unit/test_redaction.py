import pytest
from phoenix_auditable_ai_flow.audit.redaction import redact_text

def test_redact_email():
    text = "Contact support@northstar.example or sales@northstar.example."
    redacted = redact_text(text)
    assert "[EMAIL_REDACTED]" in redacted
    assert "support@northstar.example" not in redacted

def test_redact_api_keys():
    text1 = "Here is my secret sk-abcdefghijklmnopqrstuvwxyz123456 key."
    assert "[API_KEY_REDACTED]" in redact_text(text1)
    
    text2 = "Google key AIzaSyA1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q."
    assert "[API_KEY_REDACTED]" in redact_text(text2)

def test_redact_bearer_token():
    text = "Authorization: Bearer mytoken123_456/789=+xyz"
    assert "Bearer [REDACTED]" in redact_text(text)

def test_redact_json_headers():
    text = '{"authorization": "Bearer mytoken", "cookie": "session=abc", "other": "value"}'
    redacted = redact_text(text)
    assert '"authorization": "[REDACTED]"' in redacted
    assert '"cookie": "[REDACTED]"' in redacted
    assert '"other": "value"' in redacted
