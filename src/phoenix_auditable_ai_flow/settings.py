import os
from pydantic import BaseModel

class Settings(BaseModel):
    env: str = os.getenv("ENV", "local")
    db_path: str = os.getenv("DB_PATH", "audit.db")
    clock_override: str = os.getenv("CLOCK_OVERRIDE", "")
    mock_provider_timeout: float = float(os.getenv("MOCK_PROVIDER_TIMEOUT", "0.0"))

settings = Settings()
