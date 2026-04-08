-- FreshOps AI — BigQuery Table Schemas (Reference)
-- These tables are created programmatically by scripts/setup_bigquery.py
-- This file serves as documentation and can be used for manual setup.

-- ════════════════════════════════════════════════════════════════
-- Dataset: inventory
-- ════════════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS `inventory.stock_levels` (
    stock_id STRING NOT NULL,
    store_id STRING NOT NULL,
    product_id STRING NOT NULL,
    product_name STRING NOT NULL,
    category STRING NOT NULL,
    subcategory STRING,
    current_quantity FLOAT64 NOT NULL,
    unit STRING NOT NULL,
    shelf_life_remaining_days INT64,
    best_before_date DATE,
    last_delivery_date DATETIME,
    storage_location STRING,
    min_stock_threshold FLOAT64,
    retail_price_per_unit FLOAT64,
    cost_price_per_unit FLOAT64,
    supplier_id STRING,
    updated_at TIMESTAMP NOT NULL
)
PARTITION BY DATE(updated_at)
CLUSTER BY store_id, category;

-- ════════════════════════════════════════════════════════════════
-- Dataset: sales
-- ════════════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS `sales.transactions` (
    transaction_id STRING NOT NULL,
    store_id STRING NOT NULL,
    product_id STRING NOT NULL,
    product_name STRING NOT NULL,
    category STRING NOT NULL,
    quantity_sold FLOAT64 NOT NULL,
    unit STRING NOT NULL,
    sale_price FLOAT64 NOT NULL,
    original_price FLOAT64,
    was_markdown BOOLEAN,
    sale_date DATE NOT NULL,
    sale_hour INT64,
    day_of_week STRING
)
PARTITION BY sale_date
CLUSTER BY store_id, category;

-- ════════════════════════════════════════════════════════════════
-- Dataset: operations
-- ════════════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS `operations.waste_log` (
    waste_id STRING NOT NULL,
    store_id STRING NOT NULL,
    product_id STRING NOT NULL,
    product_name STRING NOT NULL,
    category STRING NOT NULL,
    quantity FLOAT64 NOT NULL,
    unit STRING NOT NULL,
    retail_value FLOAT64,
    cost_value FLOAT64,
    waste_reason STRING NOT NULL,
    waste_date DATE NOT NULL,
    logged_by STRING,
    was_markdown_attempted BOOLEAN,
    created_at TIMESTAMP NOT NULL
)
PARTITION BY waste_date
CLUSTER BY store_id, category;

CREATE TABLE IF NOT EXISTS `operations.quality_assessments` (
    assessment_id STRING NOT NULL,
    store_id STRING NOT NULL,
    assessed_by STRING NOT NULL,
    product_name STRING NOT NULL,
    category STRING,
    status STRING NOT NULL, -- good, watch, markdown, remove
    confidence FLOAT64,
    notes STRING,
    image_reference STRING,
    action_taken STRING,
    markdown_id STRING,
    assessed_at TIMESTAMP NOT NULL
)
PARTITION BY DATE(assessed_at)
CLUSTER BY store_id, status;

CREATE TABLE IF NOT EXISTS `operations.order_recommendations` (
    recommendation_id STRING NOT NULL,
    store_id STRING NOT NULL,
    product_id STRING NOT NULL,
    product_name STRING NOT NULL,
    category STRING NOT NULL,
    recommended_quantity FLOAT64 NOT NULL,
    unit STRING NOT NULL,
    current_stock FLOAT64,
    avg_daily_sales FLOAT64,
    days_until_delivery INT64,
    reasoning STRING,
    adjustment_factors JSON,
    confidence FLOAT64,
    status STRING,
    created_at TIMESTAMP NOT NULL,
    reviewed_by STRING,
    reviewed_at TIMESTAMP
)
PARTITION BY DATE(created_at)
CLUSTER BY store_id, category, status;

CREATE TABLE IF NOT EXISTS `operations.agent_trajectory_log` (
    trace_id STRING NOT NULL,
    session_id STRING NOT NULL,
    store_id STRING,
    user_id STRING,
    agent_name STRING NOT NULL,
    parent_agent STRING,
    step_number INT64,
    action_type STRING,
    tool_name STRING,
    tool_input_summary STRING,
    tool_output_summary STRING,
    model_name STRING,
    latency_ms INT64,
    token_count_input INT64,
    token_count_output INT64,
    error STRING,
    timestamp TIMESTAMP NOT NULL
)
PARTITION BY DATE(timestamp)
CLUSTER BY agent_name, action_type;
