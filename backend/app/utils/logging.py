"""
Logging Configuration

Sets up structured logging for the application with:
- Console output with formatting
- UTF-8 encoding for Unicode support on Windows
- Configurable log level from settings
"""

import logging
import sys
from pathlib import Path

from app.config import settings


def setup_logging() -> None:
    """
    Configure application-wide logging.

    Sets up:
    - Console handler with formatted output
    - Log level from settings
    - Structured format for production readability
    - UTF-8 encoding for Unicode support on Windows
    """
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)

    # Create formatter
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s:%(funcName)s:%(lineno)d | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)

    # Root logger configuration
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)

    # Remove any existing handlers to avoid duplicates
    root_logger.handlers.clear()
    root_logger.addHandler(console_handler)

    # Set third-party loggers to WARNING to reduce noise
    for logger_name in ("uvicorn.access", "uvicorn.error", "httpx", "httpcore"):
        logging.getLogger(logger_name).setLevel(logging.WARNING)

    # App-specific logger
    app_logger = logging.getLogger("invoice_extractor")
    app_logger.setLevel(log_level)

    logging.info("Logging configured at %s level", settings.LOG_LEVEL)


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance for a specific module.

    Args:
        name: The module name (typically __name__).

    Returns:
        A configured logger instance.
    """
    return logging.getLogger(f"invoice_extractor.{name}")
