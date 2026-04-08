"""FreshOps AI — Chat Interface Component."""

import streamlit as st
import requests
import os

AGENT_ENDPOINT = os.getenv("AGENT_ENGINE_ENDPOINT", "http://localhost:8000")


def get_agent_response(message: str, session_id: str, store_id: str) -> str:
    """Send a message to the agent and get a response."""
    try:
        response = requests.post(
            f"{AGENT_ENDPOINT}/chat",
            json={
                "message": message,
                "session_id": session_id,
                "context": {"store_id": store_id},
            },
            timeout=60,
        )
        if response.ok:
            data = response.json()
            return data.get("response", "No response received.")
        return f"Error: {response.status_code}"
    except requests.exceptions.ConnectionError:
        return (
            "⚠️ Agent not connected. To start the agent locally, run:\n\n"
            "```\nmake run-api\n```\n\n"
            "Or deploy to Agent Engine with `make deploy`."
        )
    except Exception as e:
        return f"Error: {str(e)}"


def render_chat():
    """Render the main chat interface."""
    st.header("💬 FreshOps Assistant")
    st.caption(f"Store: {st.session_state.get('store_id', 'STORE-0142')}")

    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "👋 Hi! I'm FreshOps AI, your fresh produce operations assistant. "
                    "I can help you with:\n\n"
                    "- **Quality checks** — upload a shelf photo and I'll assess freshness\n"
                    "- **Policy lookups** — ask about markdown rules, food safety, seasonal ranges\n"
                    "- **Order recommendations** — I'll factor in stock, sales, and weather\n"
                    "- **Reports** — waste summaries, markdown efficiency, KPIs\n\n"
                    "What can I help you with today?"
                ),
            }
        ]

    if "session_id" not in st.session_state:
        import uuid
        st.session_state.session_id = str(uuid.uuid4())

    # Display chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Chat input
    if prompt := st.chat_input("Ask about stock, policies, orders, or upload a photo..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = get_agent_response(
                    prompt,
                    st.session_state.session_id,
                    st.session_state.get("store_id", "STORE-0142"),
                )
            st.markdown(response)

        st.session_state.messages.append({"role": "assistant", "content": response})
