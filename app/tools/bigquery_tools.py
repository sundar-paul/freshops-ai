"""FreshOps AI — BigQuery Tools for agent data access."""

from google.adk.tools import ToolContext
from google.cloud import bigquery
from app.config.settings import settings
from datetime import datetime

bq_client = bigquery.Client(project=settings.GCP_PROJECT_ID)
PROJECT = settings.GCP_PROJECT_ID


def query_stock_levels(
    product_category: str,
    store_id: str,
    tool_context: ToolContext,
) -> dict:
    """Query current stock levels for a product category at a specific store.

    Args:
        product_category: The produce category (e.g., 'fruit', 'vegetables',
                         'bakery', 'salads') or a specific product like 'bananas'.
        store_id: The store identifier (e.g., 'STORE-0142').

    Returns:
        dict with stock levels including product name, current quantity,
        unit, shelf life remaining days, and last delivery date.
    """
    query = f"""
        SELECT product_name, current_quantity, unit,
               shelf_life_remaining_days, last_delivery_date, storage_location,
               retail_price_per_unit, min_stock_threshold
        FROM `{PROJECT}.inventory.stock_levels`
        WHERE LOWER(category) LIKE LOWER(@category)
          AND store_id = @store_id
          AND current_quantity > 0
        ORDER BY shelf_life_remaining_days ASC
    """
    job_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("category", "STRING", f"%{product_category}%"),
            bigquery.ScalarQueryParameter("store_id", "STRING", store_id),
        ]
    )
    results = bq_client.query(query, job_config=job_config).result()
    rows = [dict(row) for row in results]

    tool_context.state["last_stock_query"] = {
        "category": product_category,
        "store_id": store_id,
        "result_count": len(rows),
        "timestamp": datetime.utcnow().isoformat(),
    }
    return {"stock_levels": rows, "total_items": len(rows)}


def get_sales_velocity(
    product_category: str,
    store_id: str,
    lookback_days: int,
    tool_context: ToolContext,
) -> dict:
    """Get average daily sales rate for a product category over a recent period.

    Args:
        product_category: The produce category or specific product name.
        store_id: The store identifier.
        lookback_days: Number of days to look back (e.g., 7, 14, 30).

    Returns:
        dict with daily average units sold, trend direction,
        peak selling days, and comparison to previous period.
    """
    query = f"""
        WITH daily_sales AS (
            SELECT product_name, sale_date,
                   SUM(quantity_sold) as daily_quantity
            FROM `{PROJECT}.sales.transactions`
            WHERE LOWER(category) LIKE LOWER(@category)
              AND store_id = @store_id
              AND sale_date >= DATE_SUB(CURRENT_DATE(), INTERVAL @days DAY)
            GROUP BY product_name, sale_date
        )
        SELECT product_name,
               ROUND(AVG(daily_quantity), 1) as avg_daily_units,
               ROUND(STDDEV(daily_quantity), 1) as std_dev,
               MAX(daily_quantity) as peak_daily,
               MIN(daily_quantity) as min_daily
        FROM daily_sales
        GROUP BY product_name
        ORDER BY avg_daily_units DESC
    """
    job_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("category", "STRING", f"%{product_category}%"),
            bigquery.ScalarQueryParameter("store_id", "STRING", store_id),
            bigquery.ScalarQueryParameter("days", "INT64", lookback_days),
        ]
    )
    results = bq_client.query(query, job_config=job_config).result()
    rows = [dict(row) for row in results]

    return {"sales_velocity": rows, "lookback_days": lookback_days, "category": product_category}


def get_waste_history(
    product_category: str,
    store_id: str,
    lookback_days: int,
    tool_context: ToolContext,
) -> dict:
    """Get waste history for a product category to inform ordering decisions.

    Args:
        product_category: The produce category or specific product name.
        store_id: The store identifier.
        lookback_days: Number of days to look back.

    Returns:
        dict with waste totals by product, reason breakdown, and cost impact.
    """
    query = f"""
        SELECT product_name,
               COUNT(*) as waste_events,
               ROUND(SUM(quantity), 1) as total_quantity,
               ROUND(SUM(cost_value), 2) as total_cost,
               STRING_AGG(DISTINCT waste_reason, ', ') as reasons
        FROM `{PROJECT}.operations.waste_log`
        WHERE LOWER(category) LIKE LOWER(@category)
          AND store_id = @store_id
          AND waste_date >= DATE_SUB(CURRENT_DATE(), INTERVAL @days DAY)
        GROUP BY product_name
        ORDER BY total_cost DESC
    """
    job_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("category", "STRING", f"%{product_category}%"),
            bigquery.ScalarQueryParameter("store_id", "STRING", store_id),
            bigquery.ScalarQueryParameter("days", "INT64", lookback_days),
        ]
    )
    results = bq_client.query(query, job_config=job_config).result()
    rows = [dict(row) for row in results]

    return {"waste_history": rows, "lookback_days": lookback_days}


def log_quality_assessment(
    store_id: str,
    assessed_by: str,
    items: list[dict],
    image_reference: str,
    tool_context: ToolContext,
) -> dict:
    """Log a quality assessment result to the operations database.

    Args:
        store_id: The store identifier.
        assessed_by: Identifier of the associate (e.g., 'associate-jane').
        items: List of assessed items, each with 'product_name', 'status'
               (good/watch/markdown/remove), 'confidence' (0-1), and optional 'notes'.
        image_reference: GCS URI or reference ID of the assessed image.

    Returns:
        dict confirming the assessment was logged with a reference ID.
    """
    assessment_id = f"QA-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
    rows_to_insert = []

    for item in items:
        rows_to_insert.append({
            "assessment_id": assessment_id,
            "store_id": store_id,
            "assessed_by": assessed_by,
            "product_name": item["product_name"],
            "category": item.get("category", ""),
            "status": item["status"],
            "confidence": item.get("confidence", 0.0),
            "notes": item.get("notes", ""),
            "image_reference": image_reference,
            "action_taken": "none",
            "assessed_at": datetime.utcnow().isoformat(),
        })

    table_ref = f"{PROJECT}.operations.quality_assessments"
    errors = bq_client.insert_rows_json(table_ref, rows_to_insert)

    if errors:
        return {"success": False, "error": str(errors[:3])}

    tool_context.state["last_assessment_id"] = assessment_id
    return {"success": True, "assessment_id": assessment_id, "items_logged": len(rows_to_insert)}


def get_daily_waste_summary(
    store_id: str,
    date: str,
    tool_context: ToolContext,
) -> dict:
    """Get waste summary for a specific store and date.

    Args:
        store_id: The store identifier.
        date: Date in YYYY-MM-DD format, or 'today' for current date.

    Returns:
        dict with waste totals by category, cost impact, and reasons.
    """
    if date == "today":
        date = datetime.utcnow().strftime("%Y-%m-%d")

    query = f"""
        SELECT category,
               COUNT(*) as item_count,
               ROUND(SUM(retail_value), 2) as total_retail_value,
               ROUND(SUM(cost_value), 2) as total_cost_value,
               STRING_AGG(DISTINCT waste_reason, ', ') as reasons
        FROM `{PROJECT}.operations.waste_log`
        WHERE store_id = @store_id AND waste_date = @date
        GROUP BY category
        ORDER BY total_cost_value DESC
    """
    job_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("store_id", "STRING", store_id),
            bigquery.ScalarQueryParameter("date", "STRING", date),
        ]
    )
    results = bq_client.query(query, job_config=job_config).result()
    rows = [dict(row) for row in results]
    total_cost = sum(r.get("total_cost_value", 0) for r in rows)

    return {"date": date, "store_id": store_id, "waste_by_category": rows, "total_cost_impact": total_cost}


def get_markdown_efficiency(
    store_id: str,
    lookback_days: int,
    tool_context: ToolContext,
) -> dict:
    """Analyze markdown effectiveness — how many marked-down items sold vs. wasted.

    Args:
        store_id: The store identifier.
        lookback_days: Number of days to analyze.

    Returns:
        dict with markdown sell-through rate, revenue recovered, and category breakdown.
    """
    # Markdown sales
    sales_query = f"""
        SELECT category,
               COUNT(*) as markdown_sales,
               ROUND(SUM(sale_price), 2) as markdown_revenue,
               ROUND(SUM(original_price - sale_price), 2) as discount_given
        FROM `{PROJECT}.sales.transactions`
        WHERE store_id = @store_id
          AND was_markdown = TRUE
          AND sale_date >= DATE_SUB(CURRENT_DATE(), INTERVAL @days DAY)
        GROUP BY category
    """
    # Waste where markdown was attempted
    waste_query = f"""
        SELECT category,
               COUNT(*) as wasted_after_markdown,
               ROUND(SUM(cost_value), 2) as wasted_cost
        FROM `{PROJECT}.operations.waste_log`
        WHERE store_id = @store_id
          AND was_markdown_attempted = TRUE
          AND waste_date >= DATE_SUB(CURRENT_DATE(), INTERVAL @days DAY)
        GROUP BY category
    """
    job_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("store_id", "STRING", store_id),
            bigquery.ScalarQueryParameter("days", "INT64", lookback_days),
        ]
    )
    sales_rows = [dict(r) for r in bq_client.query(sales_query, job_config=job_config).result()]
    waste_rows = [dict(r) for r in bq_client.query(waste_query, job_config=job_config).result()]

    return {
        "markdown_sales": sales_rows,
        "markdown_waste": waste_rows,
        "lookback_days": lookback_days,
        "store_id": store_id,
    }


def get_quality_assessment_history(
    store_id: str,
    lookback_days: int,
    tool_context: ToolContext,
) -> dict:
    """Get historical quality assessment data for trend analysis.

    Args:
        store_id: The store identifier.
        lookback_days: Number of days to look back.

    Returns:
        dict with assessment counts by status, category breakdown, and trends.
    """
    query = f"""
        SELECT status,
               category,
               COUNT(*) as assessment_count,
               ROUND(AVG(confidence), 2) as avg_confidence
        FROM `{PROJECT}.operations.quality_assessments`
        WHERE store_id = @store_id
          AND assessed_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL @days DAY)
        GROUP BY status, category
        ORDER BY assessment_count DESC
    """
    job_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("store_id", "STRING", store_id),
            bigquery.ScalarQueryParameter("days", "INT64", lookback_days),
        ]
    )
    results = bq_client.query(query, job_config=job_config).result()
    rows = [dict(row) for row in results]

    return {"assessments": rows, "lookback_days": lookback_days, "store_id": store_id}
