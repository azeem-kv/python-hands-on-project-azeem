"""Application logging configuration."""
import logging
import sys
from app.core.config import get_settings


def setup_logging() -> logging.Logger:
    """Configure application-wide logging and return the app logger."""
    settings = get_settings()
    level = logging.DEBUG if settings.debug else logging.INFO

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)

    logger = logging.getLogger("oms")
    logger.setLevel(level)
    logger.handlers.clear()
    logger.addHandler(console_handler)
    logger.propagate = False

    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)

    return logger


def get_logger(name: str = "oms") -> logging.Logger:
    """Get a named child logger."""
    return logging.getLogger(f"oms.{name}")
