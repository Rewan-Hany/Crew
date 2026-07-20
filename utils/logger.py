"""
إعداد نظام Logging موحّد لكل المشروع.

الاستخدام:
    from utils.logger import get_logger
    logger = get_logger(__name__)
    logger.info("something happened")
"""

import logging
import sys

from config.settings import settings

_LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def _configure_root_logger() -> None:
    root_logger = logging.getLogger()
    if root_logger.handlers:
        # already configured (e.g. reload in dev mode) — avoid duplicate handlers
        return

    root_logger.setLevel(settings.LOG_LEVEL.upper())

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter(_LOG_FORMAT, datefmt=_DATE_FORMAT))
    root_logger.addHandler(handler)


_configure_root_logger()


def get_logger(name: str) -> logging.Logger:
    """يرجع Logger مضبوط بنفس الفورمات في كل المشروع."""
    return logging.getLogger(name)
