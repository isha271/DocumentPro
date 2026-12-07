"""Resilient retry and error-handling utilities for multi-agent execution."""

from functools import wraps
from tenacity import retry, stop_after_attempt, wait_exponential
from app.utils.logger import get_logger

logger = get_logger(__name__)


def agent_retry(max_attempts: int = 3):
    """Decorator to retry agent tasks with exponential backoff on transient failures."""

    def decorator(func):
        @retry(
            stop=stop_after_attempt(max_attempts),
            wait=wait_exponential(multiplier=0.5, min=0.5, max=5),
            reraise=True,
        )
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as exc:
                logger.error("Agent task %s failed: %s", func.__name__, exc)
                raise

        return wrapper

    return decorator
