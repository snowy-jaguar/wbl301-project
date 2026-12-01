"""Unit tests for the log formatters and setup."""

import json
import logging
import sys

from app.core import logging_config


def _record(
    name: str = "app.test", msg: str = "hello", exc_info=None
) -> logging.LogRecord:
    return logging.LogRecord(name, logging.INFO, __file__, 1, msg, None, exc_info)


def test_json_formatter_emits_one_json_object():
    entry = json.loads(logging_config.JsonFormatter().format(_record()))
    assert entry["level"] == "INFO"
    assert entry["logger"] == "app.test"
    assert entry["message"] == "hello"
    assert entry["timestamp"].endswith("+00:00")


def test_json_formatter_includes_exception():
    try:
        raise ValueError("boom")
    except ValueError:
        record = _record(exc_info=sys.exc_info())
    entry = json.loads(logging_config.JsonFormatter().format(record))
    assert "ValueError: boom" in entry["exc_info"]
