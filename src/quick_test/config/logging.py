from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler

from quick_test.config.settings import LOG_DIR, LOG_FILE


def configure_logging() -> None:
    """Configure console and rotating-file logging once at application startup.

    Raises:
        OSError: If the log directory or log file cannot be created or opened.
    """

    LOG_DIR.mkdir(exist_ok=True)
    root_logger = logging.getLogger()

    if root_logger.handlers:
        return

    root_logger.setLevel(logging.DEBUG)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(
        logging.Formatter("[%(name)s] [%(levelname)s] %(message)s")
    )

    # File handler
    file_handler = RotatingFileHandler(
        filename=LOG_FILE,
        maxBytes=5 * 1024 * 1024,  # 5 MB
        backupCount=5,
        encoding="utf-8",
    )

    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(
        logging.Formatter(
            "[%(asctime)s] "
            "[%(name)s] "
            "[%(levelname)s] "
            "[%(module)s:%(lineno)d] "
            "%(message)s"
        )
    )

    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)


def smoke_test() -> None:
    """Emit sample messages at each severity to check the logging setup."""
    logger = logging.getLogger(__name__)
    logger.debug("This is a very low-level information.")
    logger.info("Here is some user-friendly information.")
    logger.warning("Uh-oh, something may be slightly malfunctioning...")
    logger.error("Oh NO! We're in serious trouble here.")
    logger.critical("Apocalypse now!")


if __name__ == "__main__":
    configure_logging()
    smoke_test()
