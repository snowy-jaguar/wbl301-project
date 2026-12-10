"""Logging setup shared by the service and CLI scripts."""

import logging


def configure_logging(level: str) -> None:
    """Send timestamped log lines to stderr at the given level."""
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
    )
