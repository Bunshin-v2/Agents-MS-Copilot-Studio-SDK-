# Common Utilities for Microsoft 365 Agents SDK

This directory contains shared utilities used across Python samples.

## Logging Module

The `logging.py` module provides comprehensive logging capabilities for agent development.

### Features

- **Multiple Log Levels**: DEBUG, INFO, WARNING, ERROR, CRITICAL
- **Structured Logging**: JSON-formatted logs for easy parsing and analysis
- **Correlation ID Tracking**: Distributed tracing across service boundaries
- **File Rotation**: Automatic log file rotation with configurable size limits
- **Console Output**: Color-coded console logging for better readability
- **Contextual Logging**: Add metadata to logs automatically
- **Agent-Specific Methods**: Event logging, metric tracking, conversation logging

### Quick Start

```python
from util.logging import setup_logging, get_logger

# Setup logging (call once at application start)
setup_logging(level="INFO", log_dir="logs", structured=True)

# Get a logger for your module
logger = get_logger(__name__)

# Use the logger
logger.info("Agent started successfully")
logger.error("Failed to process request", extra={"request_id": "123"})
```

### Basic Usage Examples

#### 1. Simple Logging

```python
from util.logging import quick_setup

# Quick setup for simple cases
logger = quick_setup(level="DEBUG")

logger.debug("Detailed debugging information")
logger.info("General information message")
logger.warning("Warning message")
logger.error("Error message")
logger.critical("Critical error!")
```

#### 2. Structured Logging (JSON)

```python
from util.logging import setup_logging, get_logger

# Enable structured logging
setup_logging(level="INFO", structured=True)
logger = get_logger(__name__)

# Logs will be output as JSON
logger.info("User message received", extra={
    "user_id": "user-123",
    "message_id": "msg-456",
    "intent": "weather_query",
    "confidence": 0.95
})
```

Output:
```json
{
  "timestamp": "2025-11-27T10:30:45.123456Z",
  "level": "INFO",
  "logger": "my_agent",
  "message": "User message received",
  "module": "agent",
  "function": "process_message",
  "line": 42,
  "user_id": "user-123",
  "message_id": "msg-456",
  "intent": "weather_query",
  "confidence": 0.95
}
```

#### 3. Correlation ID Tracking

```python
from util.logging import CorrelationContext, get_logger

logger = get_logger(__name__)

# Automatically track operations with correlation ID
with CorrelationContext("request-abc-123"):
    logger.info("Processing request")
    process_user_message()  # All logs inside will include correlation_id
    logger.info("Request completed")
```

#### 4. Event Logging

```python
from util.logging import get_logger

logger = get_logger(__name__)

# Log structured events
logger.log_event(
    "agent_initialized",
    event_data={
        "agent_type": "weather_agent",
        "version": "1.0.0",
        "config": {"temperature_unit": "celsius"}
    }
)

logger.log_event(
    "message_received",
    event_data={"message_id": "msg-789", "channel": "teams"},
    level="INFO"
)
```

#### 5. Metric Logging

```python
from util.logging import get_logger

logger = get_logger(__name__)

# Log metrics for monitoring
logger.log_metric(
    "response_time",
    value=1.234,
    unit="seconds",
    tags={"endpoint": "/api/chat", "status": "success"}
)

logger.log_metric(
    "token_count",
    value=150,
    unit="tokens",
    tags={"model": "gpt-4", "operation": "completion"}
)
```

#### 6. Agent Action Logging

```python
from util.logging import get_logger

logger = get_logger(__name__)

# Log agent actions with context
logger.log_agent_action(
    "weather_plugin_invoked",
    agent_id="agent-001",
    metadata={
        "location": "Seattle",
        "temperature": 72,
        "conditions": "partly_cloudy"
    }
)
```

#### 7. Error Logging with Context

```python
from util.logging import get_logger

logger = get_logger(__name__)

try:
    result = process_request(data)
except Exception as e:
    logger.log_error_with_context(
        error=e,
        context={
            "request_id": "req-123",
            "user_id": "user-456",
            "operation": "process_request"
        },
        include_traceback=True
    )
```

#### 8. Conversation Turn Logging

```python
from util.logging import get_logger

logger = get_logger(__name__)

# Log conversation turns for analysis
logger.log_conversation_turn(
    turn_number=1,
    user_message="What's the weather in Seattle?",
    agent_response="It's currently 72°F and partly cloudy in Seattle.",
    metadata={
        "intent": "weather_query",
        "entities": {"location": "Seattle"},
        "confidence": 0.98
    }
)
```

#### 9. Contextual Logging

```python
from util.logging import log_context, get_logger

logger = get_logger(__name__)

# All logs within the context will include these fields
with log_context(session_id="session-123", user_id="user-456"):
    logger.info("Session started")
    logger.info("User authenticated")
    # session_id and user_id automatically included in all logs
```

#### 10. Advanced Configuration

```python
from util.logging import setup_logging, get_logger

# Advanced setup with all options
setup_logging(
    level="DEBUG",                        # Log level
    log_dir="/var/log/agents",           # Log directory
    max_bytes=20 * 1024 * 1024,          # 20MB file size
    backup_count=10,                      # Keep 10 backup files
    structured=True,                      # JSON format
    enable_console=True,                  # Console output
    enable_colors=True,                   # Colored console
    format_string=None                    # Custom format (if not structured)
)

logger = get_logger(__name__, level="DEBUG")
```

### Integration with Agents

```python
# In your agent code
from util.logging import setup_logging, get_logger, CorrelationContext

class MyAgent:
    def __init__(self):
        self.logger = get_logger(__name__)
        self.logger.info("Agent initialized", extra={"agent_type": "MyAgent"})

    async def on_message(self, activity):
        # Create correlation context for this message
        correlation_id = activity.id

        with CorrelationContext(correlation_id):
            self.logger.info(
                "Message received",
                extra={
                    "activity_id": activity.id,
                    "from": activity.from_property.name,
                    "text": activity.text
                }
            )

            try:
                response = await self.process_message(activity.text)

                self.logger.log_conversation_turn(
                    turn_number=getattr(activity, 'turn_number', 0),
                    user_message=activity.text,
                    agent_response=response,
                    metadata={"activity_id": activity.id}
                )

                return response

            except Exception as e:
                self.logger.log_error_with_context(
                    error=e,
                    context={
                        "activity_id": activity.id,
                        "message_text": activity.text
                    }
                )
                raise

# In your main.py
if __name__ == "__main__":
    # Setup logging at application start
    setup_logging(
        level="INFO",
        log_dir="logs",
        structured=True,
        enable_console=True
    )

    agent = MyAgent()
    # ... start server
```

### Configuration Options

#### Log Levels

- `DEBUG`: Detailed diagnostic information
- `INFO`: General informational messages
- `WARNING`: Warning messages for potentially harmful situations
- `ERROR`: Error messages for serious problems
- `CRITICAL`: Critical errors that may cause application failure

#### Output Formats

**Standard Format** (structured=False):
```
2025-11-27 10:30:45,123 - agent.main - INFO - Agent started [main.py:42]
```

**Structured Format** (structured=True):
```json
{"timestamp": "2025-11-27T10:30:45.123Z", "level": "INFO", "logger": "agent.main", "message": "Agent started", "module": "main", "function": "start", "line": 42}
```

### Best Practices

1. **Initialize logging early**: Call `setup_logging()` at the start of your application
2. **Use appropriate log levels**: Don't log everything as INFO
3. **Include context**: Use `extra` parameter to add metadata
4. **Use correlation IDs**: Track related operations across services
5. **Log at boundaries**: Log at entry/exit points of major operations
6. **Don't log sensitive data**: Avoid logging passwords, tokens, PII
7. **Use structured logging in production**: Easier to parse and analyze
8. **Monitor log file sizes**: Configure appropriate rotation settings

### Performance Considerations

- Logging has minimal performance impact in production (INFO level and above)
- DEBUG logging can be verbose; use sparingly in production
- Structured (JSON) logging has slightly more overhead than standard logging
- File I/O is buffered and shouldn't impact performance significantly
- Use correlation IDs to track performance across distributed systems

### Testing

```python
import logging
from util.logging import get_logger, CorrelationContext

def test_correlation_context():
    """Test that correlation IDs are properly tracked."""
    logger = get_logger(__name__)

    # Clear handlers for testing
    logging.getLogger().handlers.clear()

    # Add a custom handler to capture logs
    handler = logging.handlers.MemoryHandler(capacity=100)
    logging.getLogger().addHandler(handler)

    with CorrelationContext("test-123"):
        logger.info("Test message")

    # Verify correlation ID was included
    assert CorrelationContext.get_current_id() is None  # Outside context
```

### Troubleshooting

**Problem**: Logs not appearing in console
- **Solution**: Ensure `enable_console=True` in `setup_logging()`

**Problem**: Log files not created
- **Solution**: Check directory permissions, ensure `log_dir` or `log_file` is specified

**Problem**: Colors not showing in console
- **Solution**: Set `enable_colors=True` and ensure terminal supports ANSI colors

**Problem**: Too many log files
- **Solution**: Adjust `backup_count` parameter in `setup_logging()`

**Problem**: JSON logs are hard to read
- **Solution**: Use standard format for development (`structured=False`), JSON for production

### Future Enhancements

Potential improvements for future versions:

- [ ] Azure Application Insights integration
- [ ] CloudWatch/ELK stack integration
- [ ] Async file handlers for better performance
- [ ] Log sampling for high-volume scenarios
- [ ] OpenTelemetry integration for distributed tracing
- [ ] Custom log processors and filters
- [ ] Log aggregation and forwarding
- [ ] Performance profiling decorators

## License

Copyright (c) Microsoft Corporation. All rights reserved.
Licensed under the MIT License.
