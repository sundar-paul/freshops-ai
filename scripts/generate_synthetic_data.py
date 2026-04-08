"""FreshOps AI — Synthetic Data Generator. Creates realistic retail data."""

import os, json, random, uuid, io
from datetime import datetime, timedelta
from dotenv import load_dotenv
from google.cloud import bigquery

load_dotenv()
PROJECT = os.getenv("GCP_PROJECT_ID", "freshops-ai-project")
LOCATION = os.getenv("GCP_LOCATION", "europe-west2")
random.seed(42)

STORES = [
    {"store_id": "STORE-0142", "name": "Leeds Kirkstall"},
    {"store_id": "STORE-0087", "name": "Manchester Trafford"},
    {"store_id": "STORE-0215", "name": "Bristol Bedminster"},
]

PRODUCTS_FILE = os.path.join(os.path.dirname(__file__), "..", "app", "data", "seed_products.json")
with open(PRODUCTS_FILE) as f:
    PRODUCTS = json.load(f)

DAYS_OF_WEEK = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
WASTE_REASONS = ["expired", "quality_decline", "damaged", "overstock", "temperature_breach"]
QUALITY_STATUSES = ["good", "good", "good", "watch", "watch", "markdown", "remove"]


def gen_stock_levels():
    rows = []
    now = datetime.utcnow()
    for store in STORES:
        for p in PRODUCTS:
            remaining = random.randint(0, p["shelf_life_days"])
            qty = round(random.uniform(2, 80), 1)
            if random.random() < 0.15:
                qty = round(random.uniform(0.5, 5), 1)
            rows.append({
                "stock_id": f"STK-{uuid.uuid4().hex[:8]}", "store_id": store["store_id"],
                "product_id": p["id"], "product_name": p["name"], "category": p["category"],
                "subcategory": p["subcategory"], "current_quantity": qty, "unit": p["unit"],
                "shelf_life_remaining_days": remaining,
                "best_before_date": (now + timedelta(days=remaining)).strftime("%Y-%m-%d"),
                "last_delivery_date": (now - timedelta(hours=random.randint(6, 72))).isoformat(),
                "storage_location": p["storage"],
                "min_stock_threshold": round(random.uniform(5, 15), 1),
                "retail_price_per_unit": p["retail_price"], "cost_price_per_unit": p["cost_price"],
                "supplier_id": f"SUP-{random.randint(100, 200)}",
                "updated_at": now.isoformat(),
            })
    return rows


def gen_sales(days_back=30):
    rows = []
    now = datetime.utcnow()
    for d in range(days_back):
        sale_date = (now - timedelta(days=d)).date()
        day_name = DAYS_OF_WEEK[sale_date.weekday()]
        is_wknd = day_name in ("Saturday", "Sunday")
        for store in STORES:
            for p in PRODUCTS:
                base = random.randint(5, 40)
                if is_wknd:
                    base = int(base * 1.4)
                daily = max(1, base + random.randint(-10, 10))
                remaining = daily
                for hour in [8, 10, 12, 14, 16, 18, 20]:
                    if remaining <= 0:
                        break
                    peak = 1.5 if 11 <= hour <= 18 else 0.6
                    qty = min(max(1, int(remaining * random.uniform(0.1, 0.3) * peak)), remaining)
                    remaining -= qty
                    is_md = random.random() < 0.08
                    price = round(p["retail_price"] * random.choice([0.5, 0.7, 0.75]), 2) if is_md else p["retail_price"]
                    rows.append({
                        "transaction_id": f"TXN-{uuid.uuid4().hex[:10]}",
                        "store_id": store["store_id"], "product_id": p["id"],
                        "product_name": p["name"], "category": p["category"],
                        "quantity_sold": float(qty), "unit": p["unit"],
                        "sale_price": price, "original_price": p["retail_price"],
                        "was_markdown": is_md, "sale_date": sale_date.isoformat(),
                        "sale_hour": hour, "day_of_week": day_name,
                    })
    return rows


def gen_waste(days_back=30):
    rows = []
    now = datetime.utcnow()
    for d in range(days_back):
        waste_date = (now - timedelta(days=d)).date()
        for store in STORES:
            for p in random.sample(PRODUCTS, k=random.randint(3, 8)):
                qty = round(random.uniform(0.5, 8), 1)
                reason = random.choice(WASTE_REASONS)
                rows.append({
                    "waste_id": f"WST-{uuid.uuid4().hex[:8]}",
                    "store_id": store["store_id"], "product_id": p["id"],
                    "product_name": p["name"], "category": p["category"],
                    "quantity": qty, "unit": p["unit"],
                    "retail_value": round(qty * p["retail_price"], 2),
                    "cost_value": round(qty * p["cost_price"], 2),
                    "waste_reason": reason, "waste_date": waste_date.isoformat(),
                    "logged_by": f"associate-{random.choice(['alice','bob','carol','dave'])}",
                    "was_markdown_attempted": reason in ("expired", "quality_decline") and random.random() < 0.6,
                    "created_at": datetime.combine(waste_date, datetime.min.time()).isoformat(),
                })
    return rows


def gen_quality_assessments(days_back=14):
    rows = []
    now = datetime.utcnow()
    notes_map = {
        "good": ["Fresh, good colour and firmness", "No issues, well within date"],
        "watch": ["Starting to soften slightly", "Minor blemishes, monitor closely"],
        "markdown": ["Browning visible, recommend 30% reduction", "Past peak, reduce today"],
        "remove": ["No longer sellable, deterioration significant", "Mould spotted, remove immediately"],
    }
    for d in range(days_back):
        dt = now - timedelta(days=d)
        for store in STORES:
            for _ in range(random.randint(2, 4)):
                p = random.choice(PRODUCTS)
                status = random.choice(QUALITY_STATUSES)
                rows.append({
                    "assessment_id": f"QA-{uuid.uuid4().hex[:8]}",
                    "store_id": store["store_id"],
                    "assessed_by": random.choice(["agent-vision", "associate-alice", "associate-bob"]),
                    "product_name": p["name"], "category": p["category"],
                    "status": status, "confidence": round(random.uniform(0.75, 0.99), 2),
                    "notes": random.choice(notes_map.get(status, ["Logged"])),
                    "image_reference": f"gs://freshops-shelf-images/{store['store_id']}/{dt.strftime('%Y%m%d')}/{uuid.uuid4().hex[:6]}.jpg",
                    "action_taken": {"good": "none", "watch": "monitored", "markdown": "markdown_applied", "remove": "removed"}.get(status, "none"),
                    "markdown_id": f"MD-{uuid.uuid4().hex[:8]}" if status == "markdown" else None,
                    "assessed_at": dt.replace(hour=random.randint(7, 18), minute=random.randint(0, 59)).isoformat(),
                })
    return rows


def load_bq(client, table_path, rows):
    if not rows:
        return
    if len(rows) > 5000:
        job_config = bigquery.LoadJobConfig(
            write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
            source_format=bigquery.SourceFormat.NEWLINE_DELIMITED_JSON,
        )
        data = "\n".join(json.dumps(r) for r in rows)
        client.load_table_from_file(io.BytesIO(data.encode()), table_path, job_config=job_config).result()
    else:
        client.insert_rows_json(table_path, rows)


def save_local(data, filename):
    path = os.path.join(os.path.dirname(__file__), "..", "app", "data", filename)
    with open(path, "w") as f:
        json.dump(data[:500] if len(data) > 500 else data, f, indent=2, default=str)


def main():
    print("=" * 60)
    print("  FreshOps AI — Synthetic Data Generator")
    print("=" * 60)
    client = bigquery.Client(project=PROJECT, location=LOCATION)

    print("\n🔄 Generating data...\n")
    stock = gen_stock_levels()
    sales = gen_sales(30)
    waste = gen_waste(30)
    quality = gen_quality_assessments(14)

    save_local(stock, "seed_inventory.json")
    save_local(waste, "seed_waste.json")
    save_local(quality, "seed_assessments.json")

    print("📤 Loading into BigQuery...\n")
    for path, data, name in [
        (f"{PROJECT}.inventory.stock_levels", stock, "stock_levels"),
        (f"{PROJECT}.sales.transactions", sales, "transactions"),
        (f"{PROJECT}.operations.waste_log", waste, "waste_log"),
        (f"{PROJECT}.operations.quality_assessments", quality, "quality_assessments"),
    ]:
        print(f"   ⏳ {name} ({len(data)} rows)...", end=" ", flush=True)
        try:
            load_bq(client, path, data)
            print("✅")
        except Exception as e:
            print(f"❌ {e}")

    total = len(stock) + len(sales) + len(waste) + len(quality)
    print(f"\n✅ Generated {total:,} rows across 4 tables\n")


if __name__ == "__main__":
    main()
