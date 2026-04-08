"""Unit tests for FreshOps AI custom tools."""

import pytest
from unittest.mock import MagicMock, patch
from app.tools.markdown_tools import trigger_markdown, get_markdown_rules
from app.tools.weather_tools import get_weather_forecast, STORE_LOCATIONS
from app.tools.reporting_tools import format_report


@pytest.fixture
def mock_tool_context():
    ctx = MagicMock()
    ctx.state = {}
    return ctx


class TestMarkdownTools:
    def test_trigger_markdown_valid(self, mock_tool_context):
        result = trigger_markdown("STORE-0142", "Bananas", 30, "approaching_expiry", mock_tool_context)
        assert result["success"] is True
        assert result["discount_percentage"] == 30
        assert "MD-" in result["markdown_id"]
        assert "session_markdowns" in mock_tool_context.state

    def test_trigger_markdown_invalid_discount(self, mock_tool_context):
        result = trigger_markdown("STORE-0142", "Bananas", 45, "overstock", mock_tool_context)
        assert result["success"] is False
        assert "error" in result

    def test_trigger_markdown_auto_approve(self, mock_tool_context):
        result = trigger_markdown("STORE-0142", "Apples", 30, "approaching_expiry", mock_tool_context)
        assert result["status"] == "auto_approved"

    def test_trigger_markdown_needs_approval(self, mock_tool_context):
        result = trigger_markdown("STORE-0142", "Apples", 75, "quality_decline", mock_tool_context)
        assert result["status"] == "pending_approval"

    def test_get_markdown_rules_fruit(self, mock_tool_context):
        result = get_markdown_rules("fruit", mock_tool_context)
        assert result["category"] == "fruit"
        assert "tiers" in result["rules"]
        assert result["rules"]["max_discount"] == 75

    def test_get_markdown_rules_bakery(self, mock_tool_context):
        result = get_markdown_rules("bakery", mock_tool_context)
        assert result["rules"]["max_discount"] == 50

    def test_get_markdown_rules_unknown_uses_default(self, mock_tool_context):
        result = get_markdown_rules("exotic_fish", mock_tool_context)
        assert "tiers" in result["rules"]


class TestWeatherTools:
    def test_get_forecast_known_store(self, mock_tool_context):
        result = get_weather_forecast("STORE-0142", 3, mock_tool_context)
        assert "forecast_days" in result
        assert len(result["forecast_days"]) == 3
        assert result["location"] == "Leeds Kirkstall"

    def test_get_forecast_unknown_store(self, mock_tool_context):
        result = get_weather_forecast("STORE-9999", 1, mock_tool_context)
        assert "error" in result

    def test_forecast_has_demand_multipliers(self, mock_tool_context):
        result = get_weather_forecast("STORE-0142", 1, mock_tool_context)
        day = result["forecast_days"][0]
        assert "demand_multipliers" in day
        assert "fruit" in day["demand_multipliers"]

    def test_forecast_updates_session_state(self, mock_tool_context):
        get_weather_forecast("STORE-0142", 2, mock_tool_context)
        assert "last_weather_forecast" in mock_tool_context.state


class TestReportingTools:
    def test_format_waste_report(self, mock_tool_context):
        data = {
            "waste_by_category": [
                {"category": "fruit", "item_count": 5, "total_cost_value": 12.50, "total_retail_value": 25.00},
                {"category": "bakery", "item_count": 3, "total_cost_value": 4.20, "total_retail_value": 8.50},
            ]
        }
        result = format_report("waste_summary", data, "STORE-0142", mock_tool_context)
        assert result["report_type"] == "waste_summary"
        assert "headline_metrics" in result
        assert result["headline_metrics"]["total_items_wasted"] == 8

    def test_format_quality_report(self, mock_tool_context):
        data = {
            "assessments": [
                {"status": "good", "category": "fruit", "assessment_count": 10, "avg_confidence": 0.92},
                {"status": "markdown", "category": "fruit", "assessment_count": 3, "avg_confidence": 0.85},
            ]
        }
        result = format_report("quality_summary", data, "STORE-0142", mock_tool_context)
        assert result["headline_metrics"]["total_assessments"] == 13

    def test_format_unknown_type(self, mock_tool_context):
        result = format_report("unknown_type", {"key": "value"}, "STORE-0142", mock_tool_context)
        assert len(result["sections"]) == 1
        assert result["sections"][0]["type"] == "json"
