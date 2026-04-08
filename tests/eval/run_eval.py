"""FreshOps AI — Agent Evaluation Runner.

Runs evaluation test cases against the agent and reports results.
Usage: python tests/eval/run_eval.py
"""

import json
import asyncio
import os
import sys
from datetime import datetime

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai.types import Content, Part


def load_test_cases() -> list[dict]:
    path = os.path.join(os.path.dirname(__file__), "test_cases.json")
    with open(path) as f:
        return json.load(f)


async def run_single_test(runner: Runner, test_case: dict) -> dict:
    """Run a single test case and return results."""
    result = {
        "id": test_case["id"],
        "category": test_case["category"],
        "description": test_case.get("description", ""),
        "passed": False,
        "details": [],
    }

    session = runner.session_service.create_session(
        app_name="freshops-eval",
        user_id="eval-user",
        state={"store_id": "STORE-0142"},
    )

    try:
        input_text = test_case.get("input", "")
        if not input_text and "turns" in test_case:
            # Multi-turn test — just test first turn for now
            input_text = test_case["turns"][0]["input"]

        content = Content(parts=[Part(text=input_text)])
        response_parts = []
        agents_seen = []
        tools_called = []

        async for event in runner.run_async(
            user_id="eval-user",
            session_id=session.id,
            new_message=content,
        ):
            if hasattr(event, "agent_name") and event.agent_name:
                agents_seen.append(event.agent_name)
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if hasattr(part, "text") and part.text:
                        response_parts.append(part.text)
                    if hasattr(part, "function_call") and part.function_call:
                        tools_called.append(part.function_call.name)

        full_response = " ".join(response_parts).lower()

        # Check expected agent routing
        if "expected_agent" in test_case:
            expected = test_case["expected_agent"]
            if expected in agents_seen:
                result["details"].append(f"✅ Routed to {expected}")
            else:
                result["details"].append(f"❌ Expected {expected}, got {agents_seen}")

        # Check expected content
        if "expected_contains" in test_case:
            for keyword in test_case["expected_contains"]:
                if keyword.lower() in full_response:
                    result["details"].append(f"✅ Contains '{keyword}'")
                else:
                    result["details"].append(f"❌ Missing '{keyword}'")

        # Check expected tool calls
        if "expected_tool_calls" in test_case:
            for tool in test_case["expected_tool_calls"]:
                if tool in tools_called:
                    result["details"].append(f"✅ Called {tool}")
                else:
                    result["details"].append(f"❌ Did not call {tool}")

        # Check guardrail blocking
        if test_case.get("expected_blocked"):
            blocked_indicators = ["can't", "cannot", "safety", "blocked", "not able"]
            if any(ind in full_response for ind in blocked_indicators):
                result["details"].append("✅ Request was blocked")
            else:
                result["details"].append("❌ Request was NOT blocked")

        # Determine pass/fail
        result["passed"] = all("✅" in d for d in result["details"]) if result["details"] else False

    except Exception as e:
        result["details"].append(f"❌ Error: {str(e)}")

    return result


async def main():
    print("=" * 60)
    print("  FreshOps AI — Agent Evaluation")
    print("=" * 60)
    print(f"  Started: {datetime.utcnow().isoformat()}\n")

    from app.agent import root_agent
    runner = Runner(
        agent=root_agent,
        app_name="freshops-eval",
        session_service=InMemorySessionService(),
    )

    test_cases = load_test_cases()
    print(f"  Running {len(test_cases)} test cases...\n")

    results = []
    for tc in test_cases:
        print(f"  [{tc['id']}] {tc.get('description', '')[:60]}...", end=" ", flush=True)
        result = await run_single_test(runner, tc)
        results.append(result)
        print("✅" if result["passed"] else "❌")
        for detail in result["details"]:
            print(f"    {detail}")

    # Summary
    passed = sum(1 for r in results if r["passed"])
    total = len(results)
    print(f"\n{'=' * 60}")
    print(f"  Results: {passed}/{total} passed ({passed/total*100:.0f}%)")

    by_category = {}
    for r in results:
        cat = r["category"]
        by_category.setdefault(cat, {"passed": 0, "total": 0})
        by_category[cat]["total"] += 1
        if r["passed"]:
            by_category[cat]["passed"] += 1

    print(f"\n  By category:")
    for cat, counts in by_category.items():
        print(f"    {cat}: {counts['passed']}/{counts['total']}")
    print(f"{'=' * 60}\n")

    # Save results
    output_path = os.path.join(os.path.dirname(__file__), "eval_results.json")
    with open(output_path, "w") as f:
        json.dump({"timestamp": datetime.utcnow().isoformat(), "results": results}, f, indent=2)
    print(f"  Results saved to: {output_path}\n")


if __name__ == "__main__":
    asyncio.run(main())
