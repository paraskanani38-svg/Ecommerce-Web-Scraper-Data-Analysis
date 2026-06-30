"""
src/logger.py
-----------
Provides one shared, consistently-configured logger for the whole project.

Why a separate module:
    If every script configured logging independently, we'd risk duplicate
    log handlers, inconsistent formatting, and logs scattered across
    multiple files. Instead, every script calls get_logger(__name__) and
    gets back a logger that:
        - writes to logs/project.log (persistent, for later review)
        - also prints to the console (so you see progress live)
        - uses one consistent timestamp + level + message format
"""

import logging
import os
import sys

# Allow this module to be imported whether it's run as part of the
# package (src.logger) or directly — both resolve config.py correctly.
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config  # noqa: E402  (import after sys.path tweak is intentional)


def get_logger(name):
    """
    Returns a configured logger instance.

    Args:
        name (str): typically __name__ of the calling module, so log
                     lines show which file produced them.

    Returns:
        logging.Logger: ready-to-use logger writing to both console and
                         logs/project.log
    """
    os.makedirs(config.LOGS_DIR, exist_ok=True)

    logger = logging.getLogger(name)

    # Guard against adding duplicate handlers if get_logger() is called
    # more than once for the same module (e.g. during testing/reruns).
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # --- File handler: writes every log line to logs/project.log ---
    file_handler = logging.FileHandler(config.LOG_FILE_PATH, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # --- Console handler: prints the same lines to the terminal ---
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger
