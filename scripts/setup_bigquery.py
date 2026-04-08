"""FreshOps AI — BigQuery Schema Setup."""

import os
from dotenv import load_dotenv
from google.cloud import bigquery

load_dotenv()
PROJECT = os.getenv("GCP_PROJECT_ID", "freshops-ai-project")
LOCATION = os.getenv("GCP_LOCATION", "europe-west2")

STOCK_LEVELS_SCHEMA = [
    bigquery.SchemaField("stock_id", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("store_id", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("product_id", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("product_name", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("category", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("subcategory", "STRING"),
    bigquery.SchemaField("current_quantity", "FLOAT64", mode="REQUIRED"),
    bigquery.SchemaField("unit", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("shelf_life_remaining_days", "INTEGER"),
    bigquery.SchemaField("best_before_date", "DATE"),
    bigquery.SchemaField("last_delivery_date", "DATETIME"),
    bigquery.SchemaField("storage_location", "STRING"),
    bigquery.SchemaField("min_stock_threshold", "FLOAT64"),
    bigquery.SchemaField("retail_price_per_unit", "FLOAT64"),
    bigquery.SchemaField("cost_price_per_unit", "FLOAT64"),
    bigquery.SchemaField("supplier_id", "STRING"),
    bigquery.SchemaField("updated_at", "TIMESTAMP", mode="REQUIRED"),
]

TRANSACTIONS_SCHEMA = [
    bigquery.SchemaField("transaction_id", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("store_id", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("product_id", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("product_name", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("category", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("quantity_sold", "FLOAT64", mode="REQUIRED"),
    bigquery.SchemaField("unit", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("sale_price", "FLOAT64", mode="REQUIRED"),
    bigquery.SchemaField("original_price", "FLOAT64"),
    bigquery.SchemaField("was_markdown", "BOOLEAN"),
    bigquery.SchemaField("sale_date", "DATE", mode="REQUIRED"),
    bigquery.SchemaField("sale_hour", "INTEGER"),
    bigquery.SchemaField("day_of_week", "STRING"),
]

WASTE_LOG_SCHEMA = [
    bigquery.SchemaField("waste_id", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("store_id", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("product_id", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("product_name", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("category", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("quantity", "FLOAT64", mode="REQUIRED"),
    bigquery.SchemaField("unit", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("retail_value", "FLOAT64"),
    bigquery.SchemaField("cost_value", "FLOAT64"),
    bigquery.SchemaField("waste_reason", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("waste_date", "DATE", mode="REQUIRED"),
    bigquery.SchemaField("logged_by", "STRING"),
    bigquery.SchemaField("was_markdown_attempted", "BOOLEAN"),
    bigquery.SchemaField("created_at", "TIMESTAMP", mode="REQUIRED"),
]

QUALITY_ASSESSMENTS_SCHEMA = [
    bigquery.SchemaField("assessment_id", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("store_id", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("assessed_by", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("product_name", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("category", "STRING"),
    bigquery.SchemaField("status", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("confidence", "FLOAT64"),
    bigquery.SchemaField("notes", "STRING"),
    bigquery.SchemaField("image_reference", "STRING"),
    bigquery.SchemaField("action_taken", "STRING"),
    bigquery.SchemaField("markdown_id", "STRING"),
    bigquery.SchemaField("assessed_at", "TIMESTAMP", mode="REQUIRED"),
]

ORDER_RECOMMENDATIONS_SCHEMA = [
    bigquery.SchemaField("recommendation_id", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("store_id", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("product_id", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("product_name", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("category", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("recommended_quantity", "FLOAT64", mode="REQUIRED"),
    bigquery.SchemaField("unit", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("current_stock", "FLOAT64"),
    bigquery.SchemaField("avg_daily_sales", "FLOAT64"),
    bigquery.SchemaField("days_until_delivery", "INTEGER"),
    bigquery.SchemaField("reasoning", "STRING"),
    bigquery.SchemaField("adjustment_factors", "JSON"),
    bigquery.SchemaField("confidence", "FLOAT64"),
    bigquery.SchemaField("status", "STRING"),
    bigquery.SchemaField("created_at", "TIMESTAMP", mode="REQUIRED"),
    bigquery.SchemaField("reviewed_by", "STRING"),
    bigquery.SchemaField("reviewed_at", "TIMESTAMP"),
]

AGENT_TRAJECTORY_SCHEMA = [
    bigquery.SchemaField("trace_id", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("session_id", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("store_id", "STRING"),
    bigquery.SchemaField("user_id", "STRING"),
    bigquery.SchemaField("agent_name", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("parent_agent", "STRING"),
    bigquery.SchemaField("step_number", "INTEGER"),
    bigquery.SchemaField("action_type", "STRING"),
    bigquery.SchemaField("tool_name", "STRING"),
    bigquery.SchemaField("tool_input_summary", "STRING"),
    bigquery.SchemaField("tool_output_summary", "STRING"),
    bigquery.SchemaField("model_name", "STRING"),
    bigquery.SchemaField("latency_ms", "INTEGER"),
    bigquery.SchemaField("token_count_input", "INTEGER"),
    bigquery.SchemaField("token_count_output", "INTEGER"),
    bigquery.SchemaField("error", "STRING"),
    bigquery.SchemaField("timestamp", "TIMESTAMP", mode="REQUIRED"),
]

TABLES = {
    "inventory": [("stock_levels", STOCK_LEVELS_SCHEMA, "updated_at", ["store_id", "category"])],
    "sales": [("transactions", TRANSACTIONS_SCHEMA, "sale_date", ["store_id", "category"])],
    "operations": [
        ("waste_log", WASTE_LOG_SCHEMA, "waste_date", ["store_id", "category"]),
        ("quality_assessments", QUALITY_ASSESSMENTS_SCHEMA, "assessed_at", ["store_id", "status"]),
        ("order_recommendations", ORDER_RECOMMENDATIONS_SCHEMA, "created_at", ["store_id", "category"]),
        ("agent_trajectory_log", AGENT_TRAJECTORY_SCHEMA, "timestamp", ["agent_name", "action_type"]),
    ],
}


def main():
    print("=" * 60)
    print("  FreshOps AI — BigQuery Schema Setup")
    print("=" * 60)
    client = bigquery.Client(project=PROJECT, location=LOCATION)

    for ds_id in ["inventory", "sales", "operations"]:
        ds = bigquery.Dataset(f"{PROJECT}.{ds_id}")
        ds.location = LOCATION
        client.create_dataset(ds, exists_ok=True)
        print(f"   ✅ Dataset: {ds_id}")

    for ds_id, tables in TABLES.items():
        for table_id, schema, partition_field, clustering in tables:
            full_id = f"{PROJECT}.{ds_id}.{table_id}"
            table = bigquery.Table(full_id, schema=schema)
            table.time_partitioning = bigquery.TimePartitioning(field=partition_field)
            table.clustering_fields = clustering
            client.create_table(table, exists_ok=True)
            print(f"      ✅ Table: {ds_id}.{table_id}")

    print(f"\n✅ BigQuery setup complete. Next: make seed-data\n")


if __name__ == "__main__":
    main()
