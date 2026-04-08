"""FreshOps AI — Image Upload for Quality Assessment."""

import streamlit as st
import requests
import base64
import os

AGENT_ENDPOINT = os.getenv("AGENT_ENGINE_ENDPOINT", "http://localhost:8000")


def render_image_upload():
    """Render the image upload and quality assessment interface."""
    st.header("📸 Quality Assessment")
    st.caption("Upload a photo of your shelf or produce for AI-powered quality analysis")

    col1, col2 = st.columns([1, 1])

    with col1:
        uploaded_file = st.file_uploader(
            "Upload shelf photo",
            type=["jpg", "jpeg", "png"],
            help="Take a photo of your produce shelf, crate, or individual items",
        )

        additional_context = st.text_area(
            "Additional context (optional)",
            placeholder="e.g., 'This is the banana shelf, morning check' or 'Bakery display end of day'",
            height=80,
        )

        assess_button = st.button("🔍 Assess Quality", type="primary", use_container_width=True)

    with col2:
        if uploaded_file:
            st.image(uploaded_file, caption="Uploaded image", use_container_width=True)

    if assess_button and uploaded_file:
        st.divider()
        st.subheader("Assessment Results")

        with st.spinner("Analyzing image with Quality Vision Agent..."):
            # Encode image to base64
            image_bytes = uploaded_file.read()
            image_b64 = base64.b64encode(image_bytes).decode("utf-8")

            message = additional_context or "Please assess the quality of the produce in this image."

            try:
                response = requests.post(
                    f"{AGENT_ENDPOINT}/chat",
                    json={
                        "message": message,
                        "session_id": st.session_state.get("session_id", "quality-check"),
                        "context": {
                            "store_id": st.session_state.get("store_id", "STORE-0142"),
                            "image": image_b64,
                            "image_type": uploaded_file.type,
                        },
                    },
                    timeout=90,
                )
                if response.ok:
                    result = response.json().get("response", "No response")
                    st.markdown(result)
                else:
                    st.error(f"Agent returned error: {response.status_code}")
            except requests.exceptions.ConnectionError:
                st.warning(
                    "⚠️ Agent not connected. Start with `make run-api` or deploy with `make deploy`."
                )
                st.info(
                    "**Demo mode:** In production, the Quality Vision Agent (Gemini 2.0 Pro) "
                    "would analyze this image, identify each product, assess freshness, "
                    "log the assessment to BigQuery, and trigger markdowns if needed."
                )
            except Exception as e:
                st.error(f"Error: {e}")

    elif assess_button and not uploaded_file:
        st.warning("Please upload an image first.")

    # Tips section
    with st.expander("📖 Tips for better assessments"):
        st.markdown("""
        - **Lighting:** Good, even lighting helps the AI assess colours accurately
        - **Angle:** Capture the full shelf section, not just a single item
        - **Distance:** Close enough to see individual product details
        - **Context:** Add notes about which department or product type for faster processing
        - **Multiple items:** The agent can assess several products in a single image
        """)
