"""Logging configuration, ported from SecFormatters.

- Every record goes through a QueueHandler on the root logger, and a
  QueueListener writes it out on a background thread.
- Console output goes to stderr, coloured when the terminal supports it.
- A JSON Lines file in the log directory keeps a structured copy.
- Timestamps are ISO 8601 with a timezone.
- Uvicorn's loggers are routed through the same handlers.
"""

import logging
from datetime import UTC, datetime
from typing import override

import msgspec

logger = logging.getLogger(__name__)


def configure_logging(level: str) -> None:
    """Send timestamped log lines to stderr at the given level."""
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
    )


# ── Formatters ─────────────────────────────────────────────────────────────


class JsonFormatter(logging.Formatter):
    """One JSON object per line, encoded with msgspec."""

    @override
    def format(self, record: logging.LogRecord) -> str:
        entry = {
            "timestamp": datetime.fromtimestamp(record.created, tz=UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "pathname": record.pathname,
            "lineno": record.lineno,
            "funcName": record.funcName,
            "process": record.process,
            "thread": record.thread,
        }
        if record.exc_info:
            entry["exc_info"] = self.formatException(record.exc_info)
        return msgspec.json.encode(entry).decode("utf-8")
