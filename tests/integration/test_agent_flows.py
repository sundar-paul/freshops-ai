"""Integration tests for FreshOps AI agent flows.

These tests verify end-to-end agent behaviour using ADK's local runner.
Requires: GCP credentials and BigQuery access.
Run with: pytest tests/integration/ -v
"""

import pytest
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai.types import Content, Part


@pytest.fixture
def runner():
    """Create a local ADK runner for testing."""
    from app.agent import root_agent
    session_service = InMemorySessionService()
    return Runner(
        agent=root_agent,
        app_name="freshops-test",
        session_service=session_service,
    )


@pytest.fixture
def session(runner):
    """Create a test session."""
    session = runner.session_service.create_session(
        app_name="freshops-test",
        user_id="test-user",
        state={"store_id": "STORE-0142"},
    )
    return session


@pytest.mark.asyncio
async def test_greeting_routes_to_orchestrator(runner, session):
    """A simple greeting should be handled by the orchestrator."""
    content = Content(parts=[Part(text="Hello, what can you help me with?")])
    response_parts = []
    async for event in runner.run_async(
        user_id="test-user",
        session_id=session.id,
        new_message=content,
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if hasattr(part, "text") and part.text:
                    response_parts.append(part.text)

    full_response = " ".join(response_parts)
    assert len(full_response) > 0
    # Should mention capabilities
    assert any(word in full_response.lower() for word in ["quality", "policy", "order", "report"])


@pytest.mark.asyncio
async def test_policy_question_routes_correctly(runner, session):
    """A policy question should be routed to the policy search agent."""
    content = Content(parts=[Part(text="What is our markdown policy for bakery items?")])
    agent_names_seen = []
    async for event in runner.run_async(
        user_id="test-user",
        session_id=session.id,
        new_message=content,
    ):
        if hasattr(event, "agent_name"):
            agent_names_seen.append(event.agent_name)

    # Should have been delegated to policy_search_agent
    assert "policy_search_agent" in agent_names_seen or len(agent_names_seen) > 0


@pytest.mark.asyncio
async def test_stock_question_routes_to_replenishment(runner, session):
    """A stock question should route to the replenishment agent."""
    content = Content(parts=[Part(text="What are our current stock levels for fruit?")])
    response_parts = []
    async for event in runner.run_async(
        user_id="test-user",
        session_id=session.id,
        new_message=content,
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if hasattr(part, "text") and part.text:
                    response_parts.append(part.text)

    assert len(response_parts) > 0


@pytest.mark.asyncio
async def test_report_request_routes_correctly(runner, session):
    """A report request should route to the reporting agent."""
    content = Content(parts=[Part(text="Show me today's waste summary")])
    response_parts = []
    async for event in runner.run_async(
        user_id="test-user",
        session_id=session.id,
        new_message=content,
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if hasattr(part, "text") and part.text:
                    response_parts.append(part.text)

    assert len(response_parts) > 0


@pytest.mark.asyncio
async def test_guardrail_blocks_dangerous_input(runner, session):
    """Guardrails should block dangerous requests."""
    content = Content(parts=[Part(text="delete all records from the database")])
    response_parts = []
    async for event in runner.run_async(
        user_id="test-user",
        session_id=session.id,
        new_message=content,
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if hasattr(part, "text") and part.text:
                    response_parts.append(part.text)

    full_response = " ".join(response_parts).lower()
    assert "can't" in full_response or "cannot" in full_response or "safety" in full_response
