"""Structured JSON logging and Prometheus-compatible metrics utilities."""

import logging
import sys
from pythonjsonlogger import jsonlogger


def setup_logging(level: int = logging.INFO) -> logging.Logger:
    """Configure structured JSON logging for production observability."""
    root_logger = logging.getLogger()
    if root_logger.handlers:
        return root_logger

    handler = logging.StreamHandler(sys.stdout)
    formatter = jsonlogger.JsonFormatter(
        "%(asctime)s %(name)s %(levelname)s %(message)s"
    )
    handler.setFormatter(formatter)
    root_logger.addHandler(handler)
    root_logger.setLevel(level)
    return root_logger


def get_logger(name: str) -> logging.Logger:
    """Return a module-scoped logger."""
    return logging.getLogger(name)
