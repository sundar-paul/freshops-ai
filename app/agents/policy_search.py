"""Policy Search Agent — Grounded retrieval from company documents."""

from google.adk.agents import LlmAgent
from google.adk.tools import VertexAiSearchTool
from app.config.prompts import POLICY_SEARCH_PROMPT
from app.config.settings import settings


policy_search_tool = VertexAiSearchTool(
    data_store_id=settings.policy_datastore_path,
)

product_search_tool = VertexAiSearchTool(
    data_store_id=settings.product_datastore_path,
)


policy_search_agent = LlmAgent(
    name="policy_search_agent",
    model="gemini-2.0-flash",  # Fast — search does the heavy lifting
    description=(
        "Specialist agent for looking up company policies, operational "
        "procedures, product information, shelf-life guidelines, seasonal "
        "range schedules, and any documented business rules. Use when "
        "the user asks 'what is our policy on...', 'when does X happen', "
        "'how should we handle...', or needs product specifications."
    ),
    instruction=POLICY_SEARCH_PROMPT,
    tools=[
        policy_search_tool,
        product_search_tool,
    ],
    output_key="policy_search_result",
)
