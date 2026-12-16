import logging
import time
from contextlib import contextmanager

logger = logging.getLogger("ecommerce_ai")


def log_exception(event: str, exc: Exception, **context) -> None:
    logger.exception("event=%s context=%s error_type=%s", event, context, type(exc).__name__)


@contextmanager
def timed_operation(name: str, **context):
    started = time.perf_counter()
    try:
        yield
    except Exception as exc:
        log_exception(name, exc, **context)
        raise
    finally:
        logger.info("operation=%s duration_ms=%.2f context=%s",
                    name, (time.perf_counter() - started) * 1000, context)
