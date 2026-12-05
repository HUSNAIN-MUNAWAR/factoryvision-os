from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import os

DEFAULT_SECRET_KEY = "development-only-change-me"
INSECURE_SECRET_KEYS = {
    DEFAULT_SECRET_KEY,
    "change-me",
    "change-me-in-production",
}
PRODUCTION_ENVIRONMENTS = {"production", "prod"}

@dataclass(frozen=True)
class Settings:
    root: Path = Path(os.getenv("FACTORYVISION_ROOT", Path(__file__).resolve().parents[1]))
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./factoryvision.db")
    environment: str = os.getenv("ENVIRONMENT", "development").strip().lower()
    artifact_dir: Path = Path(os.getenv("ARTIFACT_DIR", "artifacts"))
    secret_key: str = os.getenv("SECRET_KEY", DEFAULT_SECRET_KEY)
    upload_max_mb: int = int(os.getenv("UPLOAD_MAX_MB", "500"))
    access_token_ttl_seconds: int = int(os.getenv("ACCESS_TOKEN_TTL_SECONDS", "3600"))

    def __post_init__(self) -> None:
        if self.environment not in PRODUCTION_ENVIRONMENTS:
            return
        if self.secret_key in INSECURE_SECRET_KEYS or len(self.secret_key) < 32:
            raise ValueError("SECRET_KEY must be a unique random value of at least 32 characters in production")
        if not 1 <= self.access_token_ttl_seconds <= 3600:
            raise ValueError("ACCESS_TOKEN_TTL_SECONDS must be between 1 and 3600 in production")
        if not 1 <= self.upload_max_mb <= 1024:
            raise ValueError("UPLOAD_MAX_MB must be between 1 and 1024 in production")

settings = Settings()
