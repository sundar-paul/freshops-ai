"""
FreshOps AI — Root Orchestrator Agent
Entry point for ADK. The `root_agent` variable is deployed to Agent Engine.
"""

from google.adk.agents import LlmAgent

from app.agents.quality_vision import quality_vision_agent
from app.agents.policy_search import policy_search_agent
from app.agents.replenishment import replenishment_agent
from app.agents.reporting import reporting_agent
from app.callbacks.logging_callbacks import (
    log_before_agent,
    log_after_agent,
)
from app.callbacks.guardrails import input_guardrail, output_guardrail
from app.config.prompts import ORCHESTRATOR_SYSTEM_PROMPT


root_agent = LlmAgent(
    name="freshops_orchestrator",
    model="gemini-2.0-flash",
    description="Root orchestrator for FreshOps AI retail operations assistant",
    instruction=ORCHESTRATOR_SYSTEM_PROMPT,
    sub_agents=[
        quality_vision_agent,
        policy_search_agent,
        replenishment_agent,
        reporting_agent,
    ],
    before_model_callback=input_guardrail,
    after_model_callback=output_guardrail,
    before_agent_callback=log_before_agent,
    after_agent_callback=log_after_agent,
    output_key="last_response",
)
