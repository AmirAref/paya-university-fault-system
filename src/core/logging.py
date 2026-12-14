"""Centralized logging configuration for Paya.

All application modules obtain their logger via ``logging.getLogger(__name__)``
and are configured by calling :func:`configure_logging` once at startup (from
``main()``). The console handler is colorized when writing to a terminal, and an
optional file handler captures full ``DEBUG`` detail for bug tracing.
"""

import logging
import sys
from pathlib import Path
from typing import Final

CONSOLE_FORMAT: Final = "%(asctime)s | %(levelname)-8s | %(message)s"
FILE_FORMAT: Final = "%(asctime)s | %(levelname)-8s | %(name)s:%(lineno)d | %(message)s"
DATE_FORMAT: Final = "%Y-%m-%d %H:%M:%S"

DEFAULT_LOG_LEVEL: Final = logging.DEBUG

# Third-party loggers that are noisy at DEBUG level; kept quieter than the app.
_SILENCED_LOGGERS: Final = {
    "pdfplumber": logging.WARNING,
    "pdfminer": logging.WARNING,
}

_LEVEL_COLORS: Final = {
    logging.DEBUG: "\x1b[36m",
    logging.INFO: "\x1b[32m",
    logging.WARNING: "\x1b[33m",
    logging.ERROR: "\x1b[31m",
    logging.CRITICAL: "\x1b[1;31m",
}
_RESET: Final = "\x1b[0m"


class ColoredFormatter(logging.Formatter):
    """Log formatter that colorizes the level name for console output."""

    def __init__(
        self,
        fmt: str,
        datefmt: str | None = None,
        *,
        use_colors: bool = True,
    ) -> None:
        """Initialize the formatter.

        Args:
            fmt: Log message format string.
            datefmt: Date format string passed to the base formatter.
            use_colors: Whether to wrap the level name in ANSI color codes.
        """
        super().__init__(fmt, datefmt)
        self._use_colors = use_colors

    def format(self, record: logging.LogRecord) -> str:
        if not self._use_colors:
            return super().format(record)
        color = _LEVEL_COLORS.get(record.levelno)
        if color is None:
            return super().format(record)
        original_levelname = record.levelname
        record.levelname = f"{color}{record.levelname}{_RESET}"
        try:
            return super().format(record)
        finally:
            record.levelname = original_levelname


def resolve_log_level(
    *, verbose: int = 0, quiet: int = 0, base: int = DEFAULT_LOG_LEVEL
) -> int:
    """Compute the effective log level from CLI verbosity flags.

    Each ``--verbose`` flag lowers the level by one notch (toward ``DEBUG``),
    while each ``--quiet`` flag raises it (toward ``CRITICAL``).

    Args:
        verbose: Number of ``--verbose`` flags.
        quiet: Number of ``--quiet`` flags.
        base: Base log level before applying the adjustments.

    Returns:
        The effective log level, clamped between ``DEBUG`` and ``CRITICAL``.
    """
    level = base - 10 * verbose + 10 * quiet
    return max(logging.DEBUG, min(level, logging.CRITICAL))


def configure_logging(
    *,
    level: int = DEFAULT_LOG_LEVEL,
    log_file: str | Path | None = None,
) -> None:
    """Configure the application-wide root logger.

    Existing root handlers are removed on every call so repeated invocations
    (e.g. in tests) reconfigure cleanly instead of stacking handlers. A colored
    console handler is always attached; an optional file handler captures
    ``DEBUG`` level records when ``log_file`` is provided.

    Args:
        level: Minimum log level for the console handler.
        log_file: Optional path to write full ``DEBUG`` level logs to.
    """
    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.setLevel(logging.DEBUG)
    root_logger.propagate = False

    for logger_name, logger_level in _SILENCED_LOGGERS.items():
        logging.getLogger(logger_name).setLevel(logger_level)

    console_handler = logging.StreamHandler(stream=sys.stderr)
    console_handler.setLevel(level)
    console_handler.setFormatter(
        ColoredFormatter(
            CONSOLE_FORMAT,
            DATE_FORMAT,
            use_colors=sys.stderr.isatty(),
        )
    )
    root_logger.addHandler(console_handler)

    if log_file is not None:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_path, encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(logging.Formatter(FILE_FORMAT, DATE_FORMAT))
        root_logger.addHandler(file_handler)
