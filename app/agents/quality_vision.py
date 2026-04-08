"""Quality Vision Agent — Analyzes shelf images for produce freshness."""

from google.adk.agents import LlmAgent
from app.tools.bigquery_tools import log_quality_assessment
from app.tools.markdown_tools import trigger_markdown, get_markdown_rules
from app.config.prompts import QUALITY_VISION_PROMPT


quality_vision_agent = LlmAgent(
    name="quality_vision_agent",
    model="gemini-2.0-pro",  # Pro for superior vision reasoning
    description=(
        "Specialist agent for analyzing images of fresh produce, "
        "shelf displays, and product quality. Use this agent when the "
        "user provides a photo or asks about produce freshness, quality, "
        "shelf appearance, or needs markdown recommendations based on "
        "visual assessment. Handles all image-based quality tasks."
    ),
    instruction=QUALITY_VISION_PROMPT,
    tools=[
        log_quality_assessment,
        trigger_markdown,
        get_markdown_rules,
    ],
    output_key="quality_assessment_result",
)
