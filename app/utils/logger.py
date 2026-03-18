"""Structured logger using loguru."""
from loguru import logger as _logger
import sys

_logger.remove()
_logger.add(
    sys.stderr,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level="DEBUG",
    colorize=True,
)
_logger.add(
    "logs/agentmesh.log",
    rotation="10 MB",
    retention="7 days",
    level="INFO",
    format="{time} | {level} | {name}:{line} - {message}",
)


def get_logger(name: str = "agentmesh"):
    return _logger.bind(name=name)
