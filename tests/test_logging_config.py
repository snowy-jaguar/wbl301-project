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


def test_console_formatter_plain_output_has_no_ansi_codes():
    line = logging_config.ConsoleFormatter(use_colors=False).format(_record())
    assert "\033[" not in line
    assert line.endswith("] INFO app.test: hello")


def test_console_formatter_colours_access_log_status():
    record = _record("uvicorn.access", '127.0.0.1:1 - "GET /health HTTP/1.1" 404')
    line = logging_config.ConsoleFormatter(use_colors=True).format(record)
    assert "\033[31m404\033[0m" in line  # 4xx in red
    assert "\033[36mGET\033[0m" in line  # GET in cyan


def test_colour_decision_is_inherited_from_environment(monkeypatch):
    monkeypatch.setenv("WBL301_LOG_COLOR", "1")
    assert logging_config.resolve_color_support() == (
        True,
        "inherited from parent process",
    )


def test_setup_logging_writes_jsonl_file(tmp_path, monkeypatch):
    monkeypatch.setenv("WBL301_LOG_COLOR", "0")
    listener = logging_config.setup_logging("INFO", tmp_path)
    logging.getLogger("app.test").warning("written to file")
    listener.stop()

    lines = (tmp_path / "app.log.jsonl").read_text().splitlines()
    messages = [json.loads(line)["message"] for line in lines]
    assert "written to file" in messages
