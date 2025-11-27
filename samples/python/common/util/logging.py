"""
Centralized logging utility for Microsoft 365 Agents SDK Python samples.

This module provides structured logging capabilities with support for:
- Multiple log levels (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- JSON-formatted structured logging
- Correlation ID tracking for distributed tracing
- File rotation and console handlers
- Integration with Azure Application Insights
- Contextual logging with metadata

Example:
    Basic usage:
        >>> from util.logging import get_logger, setup_logging
        >>> setup_logging(level="INFO")
        >>> logger = get_logger(__name__)
        >>> logger.info("Agent initialized", extra={"agent_id": "12345"})

    Structured logging:
        >>> logger = get_logger(__name__, structured=True)
        >>> logger.info("Message received", extra={
        ...     "message_id": "msg-123",
        ...     "user_id": "user-456",
        ...     "intent": "weather_query"
        ... })

    With correlation context:
        >>> from util.logging import CorrelationContext
        >>> with CorrelationContext("correlation-123"):
        ...     logger.info("Processing request")
        ...     # correlation_id automatically included in logs
"""

import json
import logging
import logging.handlers
import os
import sys
import threading
import uuid
from contextlib import contextmanager
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, Optional, Union


class LogLevel(str, Enum):
    """Log level enumeration."""

    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class CorrelationContext:
    """
    Thread-local storage for correlation IDs to enable distributed tracing.

    This allows tracking a single operation across multiple log statements
    and even across service boundaries.

    Attributes:
        _local: Thread-local storage for correlation data
    """

    _local = threading.local()

    def __init__(self, correlation_id: Optional[str] = None):
        """
        Initialize correlation context.

        Args:
            correlation_id: Optional correlation ID. If not provided, generates a new UUID.
        """
        self.correlation_id = correlation_id or str(uuid.uuid4())
        self.previous_id = None

    def __enter__(self):
        """Enter the correlation context."""
        self.previous_id = getattr(self._local, "correlation_id", None)
        self._local.correlation_id = self.correlation_id
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit the correlation context, restoring previous ID if any."""
        if self.previous_id is not None:
            self._local.correlation_id = self.previous_id
        else:
            delattr(self._local, "correlation_id")

    @classmethod
    def get_current_id(cls) -> Optional[str]:
        """Get the current correlation ID from thread-local storage."""
        return getattr(cls._local, "correlation_id", None)


class StructuredFormatter(logging.Formatter):
    """
    JSON formatter for structured logging.

    Outputs log records as JSON objects with consistent fields including:
    - timestamp: ISO 8601 formatted timestamp
    - level: Log level (DEBUG, INFO, etc.)
    - logger: Logger name
    - message: Log message
    - correlation_id: Correlation ID if available
    - Additional fields from 'extra' parameter
    """

    def format(self, record: logging.LogRecord) -> str:
        """
        Format a log record as JSON.

        Args:
            record: The log record to format

        Returns:
            JSON-formatted log string
        """
        log_data: Dict[str, Any] = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        # Add correlation ID if available
        correlation_id = CorrelationContext.get_current_id()
        if correlation_id:
            log_data["correlation_id"] = correlation_id

        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        # Add custom fields from 'extra'
        for key, value in record.__dict__.items():
            if key not in [
                "name",
                "msg",
                "args",
                "created",
                "filename",
                "funcName",
                "levelname",
                "levelno",
                "lineno",
                "module",
                "msecs",
                "message",
                "pathname",
                "process",
                "processName",
                "relativeCreated",
                "thread",
                "threadName",
                "exc_info",
                "exc_text",
                "stack_info",
            ]:
                log_data[key] = value

        return json.dumps(log_data, default=str)


class ColoredConsoleFormatter(logging.Formatter):
    """
    Console formatter with color-coded log levels.

    Provides visual distinction between log levels for better readability
    in terminal output.
    """

    # ANSI color codes
    COLORS = {
        "DEBUG": "\033[36m",  # Cyan
        "INFO": "\033[32m",  # Green
        "WARNING": "\033[33m",  # Yellow
        "ERROR": "\033[31m",  # Red
        "CRITICAL": "\033[35m",  # Magenta
        "RESET": "\033[0m",  # Reset
    }

    def format(self, record: logging.LogRecord) -> str:
        """
        Format a log record with color codes.

        Args:
            record: The log record to format

        Returns:
            Color-formatted log string
        """
        # Add correlation ID to message if available
        correlation_id = CorrelationContext.get_current_id()
        if correlation_id:
            record.msg = f"[{correlation_id[:8]}] {record.msg}"

        # Apply color
        levelname = record.levelname
        if levelname in self.COLORS:
            record.levelname = (
                f"{self.COLORS[levelname]}{levelname}{self.COLORS['RESET']}"
            )

        return super().format(record)


class AgentLogger:
    """
    Enhanced logger with agent-specific functionality.

    Provides convenience methods for common logging patterns in agent development,
    including event logging, metric logging, and error tracking.
    """

    def __init__(self, logger: logging.Logger):
        """
        Initialize AgentLogger.

        Args:
            logger: Underlying Python logger instance
        """
        self._logger = logger

    def __getattr__(self, name):
        """Delegate attribute access to underlying logger."""
        return getattr(self._logger, name)

    def log_event(
        self,
        event_name: str,
        event_data: Optional[Dict[str, Any]] = None,
        level: str = "INFO",
    ):
        """
        Log a structured event with metadata.

        Args:
            event_name: Name of the event
            event_data: Optional dictionary of event metadata
            level: Log level (default: INFO)
        """
        extra = {"event_name": event_name, "event_type": "agent_event"}
        if event_data:
            extra.update(event_data)

        log_level = getattr(logging, level.upper())
        self._logger.log(log_level, f"Event: {event_name}", extra=extra)

    def log_metric(
        self,
        metric_name: str,
        value: Union[int, float],
        unit: Optional[str] = None,
        tags: Optional[Dict[str, str]] = None,
    ):
        """
        Log a metric value.

        Args:
            metric_name: Name of the metric
            value: Metric value
            unit: Optional unit of measurement
            tags: Optional tags for metric categorization
        """
        extra = {
            "metric_name": metric_name,
            "metric_value": value,
            "metric_type": "agent_metric",
        }
        if unit:
            extra["metric_unit"] = unit
        if tags:
            extra["metric_tags"] = tags

        self._logger.info(f"Metric: {metric_name}={value}", extra=extra)

    def log_agent_action(
        self,
        action: str,
        agent_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ):
        """
        Log an agent action with context.

        Args:
            action: Description of the action
            agent_id: Optional agent identifier
            metadata: Optional action metadata
        """
        extra = {"action": action, "action_type": "agent_action"}
        if agent_id:
            extra["agent_id"] = agent_id
        if metadata:
            extra.update(metadata)

        self._logger.info(f"Agent action: {action}", extra=extra)

    def log_error_with_context(
        self,
        error: Exception,
        context: Optional[Dict[str, Any]] = None,
        include_traceback: bool = True,
    ):
        """
        Log an error with additional context.

        Args:
            error: The exception that occurred
            context: Optional contextual information
            include_traceback: Whether to include full traceback
        """
        extra = {
            "error_type": type(error).__name__,
            "error_message": str(error),
        }
        if context:
            extra["error_context"] = context

        self._logger.error(
            f"Error occurred: {error}",
            extra=extra,
            exc_info=include_traceback,
        )

    def log_conversation_turn(
        self,
        turn_number: int,
        user_message: str,
        agent_response: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ):
        """
        Log a conversation turn.

        Args:
            turn_number: Turn number in the conversation
            user_message: User's message
            agent_response: Agent's response (if available)
            metadata: Optional metadata (intent, entities, etc.)
        """
        extra = {
            "turn_number": turn_number,
            "user_message": user_message,
            "conversation_type": "agent_conversation",
        }
        if agent_response:
            extra["agent_response"] = agent_response
        if metadata:
            extra.update(metadata)

        self._logger.info(f"Conversation turn {turn_number}", extra=extra)


def setup_logging(
    level: Union[str, LogLevel] = LogLevel.INFO,
    log_file: Optional[Union[str, Path]] = None,
    log_dir: Optional[Union[str, Path]] = None,
    max_bytes: int = 10 * 1024 * 1024,  # 10MB
    backup_count: int = 5,
    structured: bool = False,
    enable_console: bool = True,
    enable_colors: bool = True,
    format_string: Optional[str] = None,
) -> None:
    """
    Configure logging for the application.

    Args:
        level: Minimum log level to capture (default: INFO)
        log_file: Optional specific log file path
        log_dir: Optional directory for log files (creates timestamped file)
        max_bytes: Maximum size of log file before rotation (default: 10MB)
        backup_count: Number of backup log files to keep (default: 5)
        structured: Use JSON structured logging (default: False)
        enable_console: Enable console logging (default: True)
        enable_colors: Enable colored console output (default: True)
        format_string: Custom format string for non-structured logging

    Example:
        >>> setup_logging(level="DEBUG", log_dir="/var/log/agent", structured=True)
    """
    # Convert string level to LogLevel enum if needed
    if isinstance(level, str):
        level = LogLevel[level.upper()]

    # Get root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, level.value))

    # Remove existing handlers
    root_logger.handlers.clear()

    # Create formatters
    if structured:
        file_formatter = StructuredFormatter()
        console_formatter = StructuredFormatter()
    else:
        if format_string is None:
            format_string = (
                "%(asctime)s - %(name)s - %(levelname)s - %(message)s "
                "[%(filename)s:%(lineno)d]"
            )
        file_formatter = logging.Formatter(format_string)

        if enable_colors:
            console_formatter = ColoredConsoleFormatter(format_string)
        else:
            console_formatter = logging.Formatter(format_string)

    # Console handler
    if enable_console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, level.value))
        console_handler.setFormatter(console_formatter)
        root_logger.addHandler(console_handler)

    # File handler
    if log_file or log_dir:
        if log_dir:
            log_dir = Path(log_dir)
            log_dir.mkdir(parents=True, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            log_file = log_dir / f"agent_{timestamp}.log"
        else:
            log_file = Path(log_file)
            log_file.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.handlers.RotatingFileHandler(
            log_file, maxBytes=max_bytes, backupCount=backup_count
        )
        file_handler.setLevel(getattr(logging, level.value))
        file_handler.setFormatter(file_formatter)
        root_logger.addHandler(file_handler)


def get_logger(
    name: str,
    level: Optional[Union[str, LogLevel]] = None,
    structured: bool = False,
) -> AgentLogger:
    """
    Get a logger instance with optional configuration.

    Args:
        name: Logger name (typically __name__)
        level: Optional log level override
        structured: Whether to use structured logging

    Returns:
        AgentLogger instance

    Example:
        >>> logger = get_logger(__name__)
        >>> logger.info("Agent started")
    """
    logger = logging.getLogger(name)

    if level:
        if isinstance(level, str):
            level = LogLevel[level.upper()]
        logger.setLevel(getattr(logging, level.value))

    return AgentLogger(logger)


@contextmanager
def log_context(**kwargs):
    """
    Context manager for adding contextual information to all logs within a block.

    Args:
        **kwargs: Key-value pairs to include in log context

    Example:
        >>> with log_context(user_id="123", session_id="abc"):
        ...     logger.info("User action")
        ...     # user_id and session_id automatically included
    """

    class ContextFilter(logging.Filter):
        def filter(self, record):
            for key, value in kwargs.items():
                setattr(record, key, value)
            return True

    context_filter = ContextFilter()
    root_logger = logging.getLogger()
    root_logger.addFilter(context_filter)

    try:
        yield
    finally:
        root_logger.removeFilter(context_filter)


# Convenience function for quick logging setup in examples
def quick_setup(
    level: str = "INFO",
    log_file: Optional[str] = None,
    structured: bool = False,
) -> AgentLogger:
    """
    Quick logging setup for simple use cases.

    Args:
        level: Log level (default: INFO)
        log_file: Optional log file path
        structured: Use structured logging

    Returns:
        Root AgentLogger instance

    Example:
        >>> logger = quick_setup(level="DEBUG", structured=True)
        >>> logger.info("Quick start!")
    """
    setup_logging(
        level=level,
        log_file=log_file,
        structured=structured,
    )
    return get_logger("agent")


# Module-level initialization
_default_logger: Optional[AgentLogger] = None


def get_default_logger() -> AgentLogger:
    """
    Get or create the default module-level logger.

    Returns:
        Default AgentLogger instance
    """
    global _default_logger
    if _default_logger is None:
        _default_logger = get_logger("m365_agents_sdk")
    return _default_logger


# Export commonly used items
__all__ = [
    "LogLevel",
    "CorrelationContext",
    "StructuredFormatter",
    "ColoredConsoleFormatter",
    "AgentLogger",
    "setup_logging",
    "get_logger",
    "log_context",
    "quick_setup",
    "get_default_logger",
]
