"""FreshOps AI — Streamlit Frontend Application."""

import streamlit as st
from components.chat import render_chat
from components.image_upload import render_image_upload
from components.dashboard import render_dashboard

st.set_page_config(
    page_title="FreshOps AI",
    page_icon="🥬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://img.icons8.com/color/96/vegetarian-food.png", width=64)
    st.title("FreshOps AI")
    st.caption("Intelligent Fresh Produce Operations")

    st.divider()

    store_id = st.selectbox(
        "Select Store",
        ["STORE-0142 — Leeds Kirkstall",
         "STORE-0087 — Manchester Trafford",
         "STORE-0215 — Bristol Bedminster"],
        index=0,
    )
    st.session_state["store_id"] = store_id.split(" — ")[0]

    st.divider()

    page = st.radio(
        "Navigation",
        ["💬 Chat", "📸 Quality Check", "📊 Dashboard"],
        index=0,
    )

    st.divider()
    st.markdown(
        "**Quick Actions**\n"
        "- Ask about stock levels\n"
        "- Upload a shelf photo\n"
        "- Check company policies\n"
        "- Get order recommendations\n"
        "- View waste reports"
    )

    st.divider()
    st.caption("Powered by Google ADK + Vertex AI")

# ── Main Content ─────────────────────────────────────────────────────────────
if page == "💬 Chat":
    render_chat()
elif page == "📸 Quality Check":
    render_image_upload()
elif page == "📊 Dashboard":
    render_dashboard()
