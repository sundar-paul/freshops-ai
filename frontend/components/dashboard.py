"""FreshOps AI — Operational Dashboard Component."""

import streamlit as st
from google.cloud import bigquery
import os
from datetime import datetime, timedelta

PROJECT = os.getenv("GCP_PROJECT_ID", "freshops-ai-project")


def _query_bq(query: str) -> list[dict]:
    """Execute a BigQuery query and return rows as dicts."""
    try:
        client = bigquery.Client(project=PROJECT)
        return [dict(row) for row in client.query(query).result()]
    except Exception as e:
        st.error(f"BigQuery error: {e}")
        return []


def render_dashboard():
    """Render the operational metrics dashboard."""
    st.header("📊 Operations Dashboard")
    store_id = st.session_state.get("store_id", "STORE-0142")
    st.caption(f"Store: {store_id}")

    # Date range
    col1, col2 = st.columns(2)
    with col1:
        lookback = st.selectbox("Period", ["Last 7 days", "Last 14 days", "Last 30 days"], index=0)
    days = {"Last 7 days": 7, "Last 14 days": 14, "Last 30 days": 30}[lookback]

    st.divider()

    # ── KPI Cards ────────────────────────────────────────────────────────
    st.subheader("Key Metrics")
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)

    # Total waste cost
    waste_rows = _query_bq(f"""
        SELECT ROUND(SUM(cost_value), 2) as total
        FROM `{PROJECT}.operations.waste_log`
        WHERE store_id = '{store_id}'
          AND waste_date >= DATE_SUB(CURRENT_DATE(), INTERVAL {days} DAY)
    """)
    waste_total = waste_rows[0]["total"] if waste_rows and waste_rows[0]["total"] else 0
    kpi1.metric("Waste Cost", f"£{waste_total:,.2f}", delta=None)

    # Total sales
    sales_rows = _query_bq(f"""
        SELECT ROUND(SUM(sale_price * quantity_sold), 2) as total
        FROM `{PROJECT}.sales.transactions`
        WHERE store_id = '{store_id}'
          AND sale_date >= DATE_SUB(CURRENT_DATE(), INTERVAL {days} DAY)
    """)
    sales_total = sales_rows[0]["total"] if sales_rows and sales_rows[0]["total"] else 0
    kpi2.metric("Sales Revenue", f"£{sales_total:,.2f}")

    # Waste rate
    waste_rate = (waste_total / sales_total * 100) if sales_total > 0 else 0
    kpi3.metric("Waste Rate", f"{waste_rate:.1f}%", delta=f"Target: <3.5%")

    # Quality assessments
    qa_rows = _query_bq(f"""
        SELECT COUNT(*) as total
        FROM `{PROJECT}.operations.quality_assessments`
        WHERE store_id = '{store_id}'
          AND assessed_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL {days} DAY)
    """)
    qa_total = qa_rows[0]["total"] if qa_rows and qa_rows[0]["total"] else 0
    kpi4.metric("Quality Checks", f"{qa_total}")

    st.divider()

    # ── Waste by Category ────────────────────────────────────────────────
    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("Waste by Category")
        waste_cat = _query_bq(f"""
            SELECT category, ROUND(SUM(cost_value), 2) as cost,
                   COUNT(*) as items
            FROM `{PROJECT}.operations.waste_log`
            WHERE store_id = '{store_id}'
              AND waste_date >= DATE_SUB(CURRENT_DATE(), INTERVAL {days} DAY)
            GROUP BY category ORDER BY cost DESC
        """)
        if waste_cat:
            st.dataframe(waste_cat, use_container_width=True, hide_index=True)
        else:
            st.info("No waste data available")

    with col_b:
        st.subheader("Top Waste Reasons")
        waste_reasons = _query_bq(f"""
            SELECT waste_reason, COUNT(*) as count,
                   ROUND(SUM(cost_value), 2) as cost
            FROM `{PROJECT}.operations.waste_log`
            WHERE store_id = '{store_id}'
              AND waste_date >= DATE_SUB(CURRENT_DATE(), INTERVAL {days} DAY)
            GROUP BY waste_reason ORDER BY cost DESC
        """)
        if waste_reasons:
            st.dataframe(waste_reasons, use_container_width=True, hide_index=True)
        else:
            st.info("No data available")

    st.divider()

    # ── Quality Assessment Breakdown ─────────────────────────────────────
    st.subheader("Quality Assessment Results")
    qa_data = _query_bq(f"""
        SELECT status, COUNT(*) as count,
               ROUND(AVG(confidence), 2) as avg_confidence
        FROM `{PROJECT}.operations.quality_assessments`
        WHERE store_id = '{store_id}'
          AND assessed_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL {days} DAY)
        GROUP BY status ORDER BY count DESC
    """)
    if qa_data:
        st.dataframe(qa_data, use_container_width=True, hide_index=True)
    else:
        st.info("No assessment data available")

    st.divider()

    # ── Agent Activity ───────────────────────────────────────────────────
    st.subheader("Agent Activity Log")
    agent_data = _query_bq(f"""
        SELECT agent_name, action_type, COUNT(*) as actions,
               ROUND(AVG(latency_ms), 0) as avg_latency_ms
        FROM `{PROJECT}.operations.agent_trajectory_log`
        WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL {days} DAY)
        GROUP BY agent_name, action_type ORDER BY actions DESC
        LIMIT 20
    """)
    if agent_data:
        st.dataframe(agent_data, use_container_width=True, hide_index=True)
    else:
        st.info("No agent trajectory data yet. Data populates once the agent processes requests.")
