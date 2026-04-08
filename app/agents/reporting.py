"""Reporting Agent — Waste summaries, markdown efficiency, KPI dashboards."""

from google.adk.agents import LlmAgent
from app.tools.bigquery_tools import (
    get_daily_waste_summary,
    get_markdown_efficiency,
    get_quality_assessment_history,
)
from app.tools.reporting_tools import format_report
from app.config.prompts import REPORTING_PROMPT


reporting_agent = LlmAgent(
    name="reporting_agent",
    model="gemini-2.0-flash",  # Structured output, less reasoning needed
    description=(
        "Specialist agent for generating operational reports and "
        "analytics summaries. Handles waste reports, markdown "
        "efficiency analysis, quality assessment summaries, and "
        "KPI dashboards. Use when the user asks for 'report', "
        "'summary', 'how did we do', 'show me the numbers', or "
        "any analytics/metrics request."
    ),
    instruction=REPORTING_PROMPT,
    tools=[
        get_daily_waste_summary,
        get_markdown_efficiency,
        get_quality_assessment_history,
        format_report,
    ],
    output_key="report_result",
)
