"""
Example demonstrating the comprehensive logging utilities.

This example shows various logging patterns and features available
in the util.logging module.
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from logging import (
    CorrelationContext,
    get_logger,
    log_context,
    quick_setup,
    setup_logging,
)


def example_basic_logging():
    """Example 1: Basic logging with different levels."""
    print("\n" + "=" * 60)
    print("Example 1: Basic Logging")
    print("=" * 60 + "\n")

    logger = quick_setup(level="DEBUG")

    logger.debug("This is a debug message")
    logger.info("This is an info message")
    logger.warning("This is a warning message")
    logger.error("This is an error message")
    logger.critical("This is a critical message")


def example_structured_logging():
    """Example 2: Structured (JSON) logging."""
    print("\n" + "=" * 60)
    print("Example 2: Structured Logging (JSON)")
    print("=" * 60 + "\n")

    setup_logging(level="INFO", structured=True)
    logger = get_logger(__name__)

    logger.info(
        "User action performed",
        extra={
            "user_id": "user-12345",
            "action": "create_agent",
            "agent_type": "weather_bot",
            "timestamp_ms": 1637012345678,
        },
    )


def example_correlation_tracking():
    """Example 3: Correlation ID tracking."""
    print("\n" + "=" * 60)
    print("Example 3: Correlation ID Tracking")
    print("=" * 60 + "\n")

    setup_logging(level="INFO", structured=False)
    logger = get_logger(__name__)

    # Simulate processing multiple requests
    for request_id in ["req-001", "req-002", "req-003"]:
        with CorrelationContext(request_id):
            logger.info(f"Processing request {request_id}")
            logger.info("Authenticating user")
            logger.info("Fetching data")
            logger.info("Generating response")
            logger.info(f"Request {request_id} completed")


def example_event_logging():
    """Example 4: Event logging."""
    print("\n" + "=" * 60)
    print("Example 4: Event Logging")
    print("=" * 60 + "\n")

    setup_logging(level="INFO", structured=True)
    logger = get_logger(__name__)

    logger.log_event(
        "agent_started",
        event_data={
            "agent_id": "agent-weather-001",
            "version": "1.2.3",
            "environment": "production",
            "config": {"temperature_unit": "celsius", "forecast_days": 7},
        },
    )

    logger.log_event(
        "message_processed",
        event_data={
            "message_id": "msg-789",
            "intent": "weather_query",
            "confidence": 0.95,
            "processing_time_ms": 234,
        },
    )


def example_metric_logging():
    """Example 5: Metric logging."""
    print("\n" + "=" * 60)
    print("Example 5: Metric Logging")
    print("=" * 60 + "\n")

    setup_logging(level="INFO", structured=True)
    logger = get_logger(__name__)

    logger.log_metric(
        "api_response_time", value=1.234, unit="seconds", tags={"endpoint": "/api/chat"}
    )

    logger.log_metric(
        "token_usage",
        value=150,
        unit="tokens",
        tags={"model": "gpt-4", "operation": "completion"},
    )

    logger.log_metric(
        "active_sessions", value=42, unit="count", tags={"region": "us-west-2"}
    )


def example_agent_action_logging():
    """Example 6: Agent action logging."""
    print("\n" + "=" * 60)
    print("Example 6: Agent Action Logging")
    print("=" * 60 + "\n")

    setup_logging(level="INFO", structured=True)
    logger = get_logger(__name__)

    logger.log_agent_action(
        "plugin_invoked",
        agent_id="agent-001",
        metadata={
            "plugin_name": "weather_plugin",
            "function": "get_forecast",
            "parameters": {"location": "Seattle, WA", "days": 7},
        },
    )


def example_error_logging():
    """Example 7: Error logging with context."""
    print("\n" + "=" * 60)
    print("Example 7: Error Logging with Context")
    print("=" * 60 + "\n")

    setup_logging(level="INFO", structured=False)
    logger = get_logger(__name__)

    try:
        # Simulate an error
        result = 10 / 0
    except Exception as e:
        logger.log_error_with_context(
            error=e,
            context={
                "operation": "calculate_result",
                "input_values": {"numerator": 10, "denominator": 0},
                "user_id": "user-456",
            },
            include_traceback=True,
        )


def example_conversation_logging():
    """Example 8: Conversation turn logging."""
    print("\n" + "=" * 60)
    print("Example 8: Conversation Turn Logging")
    print("=" * 60 + "\n")

    setup_logging(level="INFO", structured=True)
    logger = get_logger(__name__)

    # Simulate a multi-turn conversation
    conversations = [
        {
            "turn": 1,
            "user": "What's the weather in Seattle?",
            "agent": "It's currently 72°F and partly cloudy in Seattle.",
            "metadata": {
                "intent": "weather_query",
                "entities": {"location": "Seattle"},
                "confidence": 0.98,
            },
        },
        {
            "turn": 2,
            "user": "How about tomorrow?",
            "agent": "Tomorrow in Seattle, expect a high of 68°F with scattered showers.",
            "metadata": {
                "intent": "weather_forecast",
                "entities": {"location": "Seattle", "time": "tomorrow"},
                "confidence": 0.92,
            },
        },
    ]

    for conv in conversations:
        logger.log_conversation_turn(
            turn_number=conv["turn"],
            user_message=conv["user"],
            agent_response=conv["agent"],
            metadata=conv["metadata"],
        )


def example_contextual_logging():
    """Example 9: Contextual logging."""
    print("\n" + "=" * 60)
    print("Example 9: Contextual Logging")
    print("=" * 60 + "\n")

    setup_logging(level="INFO", structured=True)
    logger = get_logger(__name__)

    # All logs within this context will include session_id and user_id
    with log_context(session_id="session-abc-123", user_id="user-456"):
        logger.info("Session started")
        logger.info("User authenticated successfully")
        logger.info("Preferences loaded")

        # Nested contexts are supported
        with log_context(operation="data_fetch"):
            logger.info("Fetching user data")
            logger.info("Data retrieved successfully")

        logger.info("Session ready")


def example_file_logging():
    """Example 10: File logging with rotation."""
    print("\n" + "=" * 60)
    print("Example 10: File Logging with Rotation")
    print("=" * 60 + "\n")

    import tempfile

    # Create temporary log directory
    log_dir = Path(tempfile.mkdtemp()) / "agent_logs"

    setup_logging(
        level="DEBUG",
        log_dir=str(log_dir),
        max_bytes=1024,  # Small size for demo (1KB)
        backup_count=3,
        structured=True,
        enable_console=True,
    )

    logger = get_logger(__name__)

    # Generate logs to trigger rotation
    for i in range(50):
        logger.info(f"Log entry {i}" * 10)  # Make entries larger

    print(f"\nLog files created in: {log_dir}")
    if log_dir.exists():
        print("Log files:")
        for log_file in sorted(log_dir.glob("*.log*")):
            size = log_file.stat().st_size
            print(f"  - {log_file.name} ({size} bytes)")


class WeatherAgent:
    """Example agent demonstrating logging integration."""

    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self.logger = get_logger(f"agent.{agent_id}")
        self.logger.log_event(
            "agent_initialized",
            event_data={"agent_id": agent_id, "agent_type": "WeatherAgent"},
        )

    async def process_message(self, message: str, user_id: str):
        """Process a user message with comprehensive logging."""
        correlation_id = f"msg-{hash(message) % 10000:04d}"

        with CorrelationContext(correlation_id):
            self.logger.info(
                "Message received",
                extra={"user_id": user_id, "message": message, "agent_id": self.agent_id},
            )

            try:
                # Simulate intent detection
                intent = "weather_query" if "weather" in message.lower() else "unknown"
                self.logger.log_metric(
                    "intent_detection_time",
                    value=0.123,
                    unit="seconds",
                    tags={"intent": intent},
                )

                # Simulate agent processing
                if intent == "weather_query":
                    self.logger.log_agent_action(
                        "weather_lookup",
                        agent_id=self.agent_id,
                        metadata={"location": "Seattle", "source": "api"},
                    )
                    response = "It's sunny and 72°F in Seattle."
                else:
                    response = "I didn't understand that. Can you ask about the weather?"

                # Log conversation turn
                self.logger.log_conversation_turn(
                    turn_number=1,
                    user_message=message,
                    agent_response=response,
                    metadata={"intent": intent, "user_id": user_id},
                )

                self.logger.info(
                    "Message processed successfully",
                    extra={"response_length": len(response)},
                )

                return response

            except Exception as e:
                self.logger.log_error_with_context(
                    error=e,
                    context={
                        "message": message,
                        "user_id": user_id,
                        "agent_id": self.agent_id,
                    },
                )
                raise


async def example_agent_integration():
    """Example 11: Complete agent integration."""
    print("\n" + "=" * 60)
    print("Example 11: Agent Integration")
    print("=" * 60 + "\n")

    setup_logging(level="INFO", structured=True, enable_console=True)

    agent = WeatherAgent("weather-001")

    # Simulate processing messages
    messages = [
        ("What's the weather in Seattle?", "user-123"),
        ("Tell me about the weather", "user-456"),
        ("Hello there", "user-789"),
    ]

    for message, user_id in messages:
        response = await agent.process_message(message, user_id)
        print(f"\nUser ({user_id}): {message}")
        print(f"Agent: {response}")
        await asyncio.sleep(0.1)  # Simulate delay


def main():
    """Run all examples."""
    print("\n" + "=" * 60)
    print("Microsoft 365 Agents SDK - Logging Examples")
    print("=" * 60)

    examples = [
        ("Basic Logging", example_basic_logging),
        ("Structured Logging", example_structured_logging),
        ("Correlation Tracking", example_correlation_tracking),
        ("Event Logging", example_event_logging),
        ("Metric Logging", example_metric_logging),
        ("Agent Action Logging", example_agent_action_logging),
        ("Error Logging", example_error_logging),
        ("Conversation Logging", example_conversation_logging),
        ("Contextual Logging", example_contextual_logging),
        ("File Logging", example_file_logging),
        ("Agent Integration", lambda: asyncio.run(example_agent_integration())),
    ]

    for i, (name, func) in enumerate(examples, 1):
        try:
            func()
        except Exception as e:
            print(f"\n❌ Example {i} ({name}) failed: {e}")

    print("\n" + "=" * 60)
    print("All examples completed!")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
