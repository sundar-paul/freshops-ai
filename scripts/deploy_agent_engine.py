"""FreshOps AI — Deploy to Vertex AI Agent Engine."""

import os
from dotenv import load_dotenv
import vertexai
from vertexai import agent_engines

load_dotenv()
PROJECT = os.getenv("GCP_PROJECT_ID", "freshops-ai-project")
LOCATION = os.getenv("GCP_LOCATION", "europe-west2")


def main():
    print("=" * 60)
    print("  FreshOps AI — Agent Engine Deployment")
    print("=" * 60)

    vertexai.init(project=PROJECT, location=LOCATION)

    print(f"\n📦 Project: {PROJECT}")
    print(f"📍 Location: {LOCATION}")
    print(f"\n⏳ Deploying agent to Agent Engine...\n")

    # Deploy the ADK agent to Agent Engine
    # This packages the app/ directory and creates a managed endpoint
    remote_agent = agent_engines.create(
        agent_engine="freshops-ai-agent",
        agent_folder="app/",
        requirements=[
            "google-adk>=0.5.0",
            "google-cloud-bigquery>=3.25.0",
            "google-cloud-storage>=2.18.0",
            "google-cloud-discoveryengine>=0.13.0",
            "google-cloud-logging>=3.11.0",
            "pydantic>=2.9.0",
            "pydantic-settings>=2.5.0",
            "python-dotenv>=1.0.1",
        ],
    )

    resource_name = remote_agent.resource_name
    print(f"\n✅ Agent deployed successfully!")
    print(f"\n📋 Resource: {resource_name}")
    print(f"\nUpdate your .env:")
    print(f"   AGENT_ENGINE_RESOURCE_ID={resource_name}")

    # Test the deployed agent
    print(f"\n🧪 Testing deployed agent...")
    session = remote_agent.create_session(user_id="test-user")
    response = remote_agent.stream_query(
        session=session.id,
        message="Hello, what can you help me with?",
    )
    for chunk in response:
        if hasattr(chunk, "text"):
            print(f"   Agent: {chunk.text[:200]}")
            break

    print(f"\n✅ Deployment verified. Agent is live.\n")


if __name__ == "__main__":
    main()
