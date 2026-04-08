"""FreshOps AI — Agent Lifecycle Logging Callbacks."""

from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmRequest, LlmResponse
from datetime import datetime
import logging
import json

logger = logging.getLogger("freshops.agent")

# Optional: Cloud Logging integration
try:
    from google.cloud import logging as cloud_logging

    cloud_client = cloud_logging.Client()
    cloud_logger = cloud_client.logger("freshops-agent")
    USE_CLOUD_LOGGING = True
except Exception:
    USE_CLOUD_LOGGING = False


def _emit_log(event: dict) -> None:
    """Emit a structured log event to both local and cloud logging."""
    logger.info(json.dumps(event))
    if USE_CLOUD_LOGGING:
        try:
            cloud_logger.log_struct(event)
        except Exception:
            pass  # Don't fail agent execution on logging errors


def log_before_agent(
    callback_context: CallbackContext,
) -> None:
    """Log when an agent begins processing a request."""
    _emit_log({
        "event": "agent_start",
        "agent_name": callback_context.agent_name,
        "session_id": callback_context.state.get("session_id", "unknown"),
        "timestamp": datetime.utcnow().isoformat(),
    })


def log_after_agent(
    callback_context: CallbackContext,
) -> None:
    """Log when an agent completes processing."""
    _emit_log({
        "event": "agent_complete",
        "agent_name": callback_context.agent_name,
        "session_id": callback_context.state.get("session_id", "unknown"),
        "timestamp": datetime.utcnow().isoformat(),
    })


def log_before_model_call(
    callback_context: CallbackContext,
    llm_request: LlmRequest,
) -> None:
    """Log every model call for observability and trajectory tracking."""
    tool_names = []
    if llm_request.tools:
        for tool in llm_request.tools:
            if hasattr(tool, "name"):
                tool_names.append(tool.name)

    _emit_log({
        "event": "model_call_start",
        "agent_name": callback_context.agent_name,
        "session_id": callback_context.state.get("session_id", "unknown"),
        "timestamp": datetime.utcnow().isoformat(),
        "model": str(getattr(llm_request, "model", "unknown")),
        "tool_count": len(tool_names),
        "tools_available": tool_names[:10],
    })


def log_after_model_call(
    callback_context: CallbackContext,
    llm_response: LlmResponse,
) -> None:
    """Log model response metadata for monitoring."""
    has_tool_calls = False
    tool_calls = []

    if llm_response and llm_response.content and llm_response.content.parts:
        for part in llm_response.content.parts:
            if hasattr(part, "function_call") and part.function_call:
                has_tool_calls = True
                tool_calls.append(part.function_call.name if hasattr(part.function_call, "name") else "unknown")

    _emit_log({
        "event": "model_call_end",
        "agent_name": callback_context.agent_name,
        "session_id": callback_context.state.get("session_id", "unknown"),
        "timestamp": datetime.utcnow().isoformat(),
        "has_tool_calls": has_tool_calls,
        "tool_calls": tool_calls,
    })
