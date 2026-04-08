"""Replenishment Advisor Agent — Data-driven order recommendations."""

from google.adk.agents import LlmAgent
from google.adk.tools import google_search
from app.tools.bigquery_tools import (
    query_stock_levels,
    get_sales_velocity,
    get_waste_history,
)
from app.tools.weather_tools import get_weather_forecast
from app.config.prompts import REPLENISHMENT_PROMPT


replenishment_agent = LlmAgent(
    name="replenishment_advisor_agent",
    model="gemini-2.0-pro",  # Complex multi-step reasoning
    description=(
        "Specialist agent for stock replenishment recommendations. "
        "Analyzes current inventory levels, sales velocity, waste "
        "patterns, weather forecasts, and local events to suggest "
        "optimal order quantities. Use when the user asks about "
        "ordering, stock levels, 'how much should we order', "
        "'are we going to run out of...', or replenishment planning."
    ),
    instruction=REPLENISHMENT_PROMPT,
    tools=[
        query_stock_levels,
        get_sales_velocity,
        get_waste_history,
        get_weather_forecast,
        google_search,  # Built-in ADK grounding tool
    ],
    output_key="replenishment_result",
)
