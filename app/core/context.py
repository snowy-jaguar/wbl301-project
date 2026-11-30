"""Application context: paths, environment and configuration in one place."""

import os
from pathlib import Path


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
