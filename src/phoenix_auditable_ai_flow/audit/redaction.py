import re

# Redaction helper for PII and API keys
EMAIL_REGEX = re.compile(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+')
API_KEY_REGEX = re.compile(r'(?:sk-[a-zA-Z0-9]{20,})|(?:AIzaSy[a-zA-Z0-9_-]{33})')
BEARER_TOKEN_REGEX = re.compile(r'(?i)bearer\s+[a-zA-Z0-9\-._~+/]+=*')
AUTHORIZATION_HEADER_REGEX = re.compile(r'(?i)"authorization"\s*:\s*"[^"]*"')
COOKIE_HEADER_REGEX = re.compile(r'(?i)"cookie"\s*:\s*"[^"]*"')

def redact_text(text: str) -> str:
    if not text:
        return text

    # Redact Bearer tokens
    text = BEARER_TOKEN_REGEX.sub("Bearer [REDACTED]", text)

    # Redact API keys
    text = API_KEY_REGEX.sub("[API_KEY_REDACTED]", text)

    # Redact Emails
    text = EMAIL_REGEX.sub("[EMAIL_REDACTED]", text)

    # Redact Authorization fields in JSON string format
    text = AUTHORIZATION_HEADER_REGEX.sub('"authorization": "[REDACTED]"', text)

    # Redact Cookie fields in JSON string format
    text = COOKIE_HEADER_REGEX.sub('"cookie": "[REDACTED]"', text)

    return text
