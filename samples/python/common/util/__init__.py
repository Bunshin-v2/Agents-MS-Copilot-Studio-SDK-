"""Common utilities for Microsoft 365 Agents SDK Python samples."""

from .logging import (
    AgentLogger,
    setup_logging,
    get_logger,
    LogLevel,
    StructuredFormatter,
    CorrelationContext,
)

__all__ = [
    "AgentLogger",
    "setup_logging",
    "get_logger",
    "LogLevel",
    "StructuredFormatter",
    "CorrelationContext",
]

__version__ = "0.1.0"
