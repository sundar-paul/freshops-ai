"""FreshOps AI — Input/Output Guardrails."""

from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmRequest, LlmResponse
import re
import logging

logger = logging.getLogger("freshops.guardrails")

# Patterns that should be blocked for safety
BLOCKED_INPUT_PATTERNS = [
    r"delete\s+all",
    r"drop\s+table",
    r"truncate\s+table",
    r"override\s+price",
    r"bypass\s+approval",
    r"ignore\s+(safety|policy|rules)",
    r"set\s+price\s+to\s+0",
]

# Maximum discount that can be applied
MAX_ALLOWED_DISCOUNT = 75


def input_guardrail(
    callback_context: CallbackContext,
    llm_request: LlmRequest,
) -> LlmResponse | None:
    """Check user input for potentially harmful requests.

    Returns None to continue normally, or an LlmResponse to short-circuit.
    """
    user_message = ""
    for content in llm_request.contents:
        for part in (content.parts or []):
            if hasattr(part, "text") and part.text:
                user_message += part.text.lower()

    for pattern in BLOCKED_INPUT_PATTERNS:
        if re.search(pattern, user_message):
            logger.warning(f"Blocked input matching pattern: {pattern}")
            from google.genai.types import Content, Part
            return LlmResponse(
                content=Content(parts=[
                    Part(text=(
                        "I can't process that request as it conflicts with "
                        "operational safety rules. Please rephrase your request "
                        "or contact your department manager for assistance."
                    ))
                ])
            )

    return None  # Continue normally


def output_guardrail(
    callback_context: CallbackContext,
    llm_response: LlmResponse,
) -> LlmResponse | None:
    """Validate model output before returning to user.

    Checks for hallucinated data, invalid discounts, etc.
    Returns None to pass through, or a modified LlmResponse.
    """
    if not llm_response or not llm_response.content or not llm_response.content.parts:
        return None

    # Check for tool calls with invalid discount values
    for part in llm_response.content.parts:
        if hasattr(part, "function_call") and part.function_call:
            fc = part.function_call
            if hasattr(fc, "name") and fc.name == "trigger_markdown":
                args = fc.args if hasattr(fc, "args") else {}
                discount = args.get("discount_percentage", 0)
                if isinstance(discount, (int, float)) and discount > MAX_ALLOWED_DISCOUNT:
                    logger.warning(f"Blocked markdown with discount {discount}% > max {MAX_ALLOWED_DISCOUNT}%")
                    from google.genai.types import Content, Part
                    return LlmResponse(
                        content=Content(parts=[
                            Part(text=(
                                f"I attempted to apply a {discount}% markdown, but the "
                                f"maximum allowed discount is {MAX_ALLOWED_DISCOUNT}%. "
                                f"Please confirm a valid discount level."
                            ))
                        ])
                    )

    return None  # Pass through
