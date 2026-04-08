"""Unit tests for FreshOps AI agent configurations."""

import pytest


class TestAgentConfiguration:
    """Verify agent definitions are correctly configured."""

    def test_root_agent_has_sub_agents(self):
        from app.agent import root_agent
        assert len(root_agent.sub_agents) == 4

    def test_root_agent_model(self):
        from app.agent import root_agent
        assert "flash" in root_agent.model.lower()

    def test_quality_vision_uses_pro(self):
        from app.agents.quality_vision import quality_vision_agent
        assert "pro" in quality_vision_agent.model.lower()

    def test_quality_vision_has_tools(self):
        from app.agents.quality_vision import quality_vision_agent
        assert len(quality_vision_agent.tools) >= 3

    def test_policy_search_has_search_tools(self):
        from app.agents.policy_search import policy_search_agent
        assert len(policy_search_agent.tools) >= 2

    def test_replenishment_has_tools(self):
        from app.agents.replenishment import replenishment_agent
        tool_count = len(replenishment_agent.tools)
        assert tool_count >= 4  # stock, sales, waste, weather + google_search

    def test_reporting_has_tools(self):
        from app.agents.reporting import reporting_agent
        assert len(reporting_agent.tools) >= 3

    def test_all_agents_have_output_key(self):
        from app.agent import root_agent
        assert root_agent.output_key is not None
        for agent in root_agent.sub_agents:
            assert agent.output_key is not None

    def test_all_agents_have_description(self):
        from app.agent import root_agent
        assert len(root_agent.description) > 20
        for agent in root_agent.sub_agents:
            assert len(agent.description) > 50

    def test_agent_names_are_unique(self):
        from app.agent import root_agent
        names = [root_agent.name] + [a.name for a in root_agent.sub_agents]
        assert len(names) == len(set(names))
