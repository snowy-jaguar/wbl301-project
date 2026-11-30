"""Application context: paths, environment and configuration in one place."""

from pathlib import Path


class AppContext:
    """Holds paths and settings; one instance lives on ``app.state.context``."""

    @property
    def base_dir(self) -> Path:
        return Path(__file__).resolve().parent.parent.parent
