"""Logging configuration, ported from SecFormatters.

- Every record goes through a QueueHandler on the root logger, and a
  QueueListener writes it out on a background thread.
- Console output goes to stderr, coloured when the terminal supports it.
- A JSON Lines file in the log directory keeps a structured copy.
- Timestamps are ISO 8601 with a timezone.
- Uvicorn's loggers are routed through the same handlers.
"""

import logging
import logging.config
import os
import queue
import re
import sys
from datetime import UTC, datetime
from logging.handlers import QueueListener
from pathlib import Path
from typing import override

import msgspec

logger = logging.getLogger(__name__)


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


# ── Colour support ─────────────────────────────────────────────────────────

# Cached in the environment so uvicorn's --reload worker, a separate process,
# makes the same decision as the reloader that spawned it.
_COLOR_ENV_VAR = "WBL301_LOG_COLOR"


def _windows_ansi_supported() -> bool:
    """Enable VT processing on legacy Windows consoles; False if that fails.

    Plain cmd.exe/conhost prints ANSI codes as literal text unless VT
    processing is switched on, and isatty() alone can't tell.
    """
    if sys.platform != "win32":
        return True
    try:
        import ctypes

        std_error_handle = -12
        enable_vt_processing = 0x0004

        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(std_error_handle)
        mode = ctypes.c_uint32()
        if not kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            return False
        if mode.value & enable_vt_processing:
            return True
        return bool(kernel32.SetConsoleMode(handle, mode.value | enable_vt_processing))
    except OSError:
        return False


def resolve_color_support() -> tuple[bool, str]:
    """Return whether to colour console output, and why."""
    cached = os.environ.get(_COLOR_ENV_VAR)
    if cached is not None:
        return cached == "1", "inherited from parent process"

    if not sys.stderr.isatty():
        use_colors, reason = False, "stderr is not a terminal"
    elif not _windows_ansi_supported():
        use_colors, reason = False, "terminal does not support ANSI escape sequences"
    else:
        use_colors, reason = True, "terminal with ANSI support detected"

    os.environ[_COLOR_ENV_VAR] = "1" if use_colors else "0"
    return use_colors, reason


# ── Console formatter ──────────────────────────────────────────────────────


class ConsoleFormatter(logging.Formatter):
    """``[date T time] LEVEL logger: message``, coloured when enabled."""

    RESET = "\033[0m"
    DATE_COLOR = "\033[36m"  # cyan
    TIME_COLOR = "\033[34m"  # blue
    NAME_COLOR = "\033[90m"  # dim grey
    LEVEL_COLORS = {
        "DEBUG": "\033[36m",  # cyan
        "INFO": "\033[32m",  # green
        "WARNING": "\033[33m",  # yellow
        "ERROR": "\033[31m",  # red
        "CRITICAL": "\033[97m\033[41m",  # white on red
    }
    # Same conventions as uvicorn's own AccessFormatter
    STATUS_COLORS = {
        "1": "\033[97m",  # bright white
        "2": "\033[32m",  # green
        "3": "\033[33m",  # yellow
        "4": "\033[31m",  # red
        "5": "\033[91m",  # bright red
    }
    METHOD_COLORS = {
        "GET": "\033[36m",  # cyan
        "POST": "\033[32m",  # green
        "PUT": "\033[33m",  # yellow
        "PATCH": "\033[35m",  # magenta
        "DELETE": "\033[31m",  # red
    }
    PATH_STYLE = "\033[4m"  # underline
    # uvicorn's access-log message: '%s - "%s %s HTTP/%s" %d'
    ACCESS_LOG_RE = re.compile(r'^(\S+) - "(\S+) (.*) HTTP/([\d.]+)" (\d{3})$')
    NAMESPACE_COLORS = {
        "uvicorn": "\033[34m",  # blue
        "app": "\033[96m",  # bright cyan
    }

    def __init__(self, use_colors: bool) -> None:
        super().__init__()
        self.use_colors = use_colors

    def _paint(self, text: str, color: str | None) -> str:
        return f"{color}{text}{self.RESET}" if color else text

    def _format_access_message(self, message: str) -> str:
        """Colour the method, path and status in a uvicorn access line.

        Parses the rendered message: QueueHandler has already merged
        record.args into it by the time the listener formats the record.
        """
        match = self.ACCESS_LOG_RE.match(message)
        if not match:
            return message
        client, method, path, http_version, status = match.groups()
        method = self._paint(method, self.METHOD_COLORS.get(method))
        path = self._paint(path, self.PATH_STYLE)
        status = self._paint(status, self.STATUS_COLORS.get(status[0]))
        return f'{client} - "{method} {path} HTTP/{http_version}" {status}'

    @override
    def format(self, record: logging.LogRecord) -> str:
        dt = datetime.fromtimestamp(record.created).astimezone()
        date_str = dt.strftime("%Y-%m-%d")
        time_str = dt.strftime("%H:%M:%S%z")
        level_name = record.levelname
        name = record.name
        message = record.getMessage()

        if self.use_colors and record.name == "uvicorn.access":
            message = self._format_access_message(message)

        if record.exc_info:
            message = f"{message}\n{self.formatException(record.exc_info)}"

        if self.use_colors:
            date_str = self._paint(date_str, self.DATE_COLOR)
            time_str = self._paint(time_str, self.TIME_COLOR)
            namespace = name.partition(".")[0]
            name = self._paint(
                name, self.NAMESPACE_COLORS.get(namespace, self.NAME_COLOR)
            )
            level_name = self._paint(level_name, self.LEVEL_COLORS.get(level_name))

        return f"[{date_str}T{time_str}] {level_name} {name}: {message}"


# ── Setup ──────────────────────────────────────────────────────────────────


def setup_logging(level: str, log_dir: Path) -> QueueListener:
    """Route all logging through a queue to the console and a JSONL file.

    Returns the started listener; call ``.stop()`` on shutdown to flush it.
    """
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "app.log.jsonl"
    log_queue: queue.Queue[logging.LogRecord] = queue.Queue(-1)

    logging.config.dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "handlers": {
                "queue": {"class": "logging.handlers.QueueHandler", "queue": log_queue},
            },
            "root": {"level": level, "handlers": ["queue"]},
            # Uvicorn installs its own handlers with propagate=False before the
            # app starts. Clear them so its records reach the root queue too.
            "loggers": {
                name: {"handlers": [], "level": "INFO", "propagate": True}
                for name in ("uvicorn", "uvicorn.error", "uvicorn.access")
            },
        }
    )

    use_colors, color_reason = resolve_color_support()
    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setFormatter(ConsoleFormatter(use_colors=use_colors))
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(JsonFormatter())

    listener = QueueListener(
        log_queue, console_handler, file_handler, respect_handler_level=True
    )
    listener.start()

    logger.info(
        "Logging configured (pid=%d, colours=%s [%s], file=%s)",
        os.getpid(),
        "on" if use_colors else "off",
        color_reason,
        log_file,
    )
    return listener
