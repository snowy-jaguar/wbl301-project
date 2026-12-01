"""Application context: paths, environment and configuration in one place."""

import os
from pathlib import Path

from fastapi import Request


class AppContext:
    """Holds paths and settings; one instance lives on ``app.state.context``."""

    @property
    def base_dir(self) -> Path:
        return Path(__file__).resolve().parent.parent.parent

    @property
    def environment(self) -> str:
        return os.environ.get("APP_ENV", "development")

    @property
    def debug(self) -> bool:
        return self.environment == "development"

    @property
    def log_level(self) -> str:
        return os.environ.get("LOG_LEVEL", "DEBUG" if self.debug else "INFO").upper()

    @property
    def log_dir(self) -> Path:
        return Path(os.environ.get("LOG_DIR", self.base_dir / "logs"))

    @property
    def max_upload_bytes(self) -> int:
        return int(os.environ.get("MAX_UPLOAD_MB", "20")) * 1024 * 1024


def get_context(request: Request) -> AppContext:
    """FastAPI dependency returning the context created at startup."""
    return request.app.state.context
