"""FreshOps AI — Phase 1 Validation. Verifies all infrastructure is set up."""

import os, sys
from dotenv import load_dotenv

load_dotenv()
PROJECT = os.getenv("GCP_PROJECT_ID", "freshops-ai-project")
PASSED = FAILED = 0


def check(name, fn):
    global PASSED, FAILED
    try:
        if fn():
            print(f"   ✅ {name}"); PASSED += 1
        else:
            print(f"   ❌ {name}"); FAILED += 1
    except Exception as e:
        print(f"   ❌ {name}: {e}"); FAILED += 1


def check_bq_datasets():
    from google.cloud import bigquery
    ds = [d.dataset_id for d in bigquery.Client(project=PROJECT).list_datasets()]
    return all(d in ds for d in ["inventory", "sales", "operations"])

def check_bq_tables():
    from google.cloud import bigquery
    c = bigquery.Client(project=PROJECT)
    for ds, tables in [("inventory", ["stock_levels"]), ("sales", ["transactions"]),
                       ("operations", ["waste_log", "quality_assessments", "order_recommendations", "agent_trajectory_log"])]:
        existing = [t.table_id for t in c.list_tables(f"{PROJECT}.{ds}")]
        if not all(t in existing for t in tables):
            return False
    return True

def check_bq_data():
    from google.cloud import bigquery
    r = list(bigquery.Client(project=PROJECT).query(f"SELECT COUNT(*) c FROM `{PROJECT}.inventory.stock_levels`").result())
    return r[0].c > 0

def check_gcs():
    from google.cloud import storage
    names = [b.name for b in storage.Client(project=PROJECT).list_buckets()]
    return sum(1 for s in ["policy-docs", "product-catalog", "shelf-images"] if any(s in n for n in names)) == 3

def check_local():
    base = os.path.join(os.path.dirname(__file__), "..", "app", "data")
    return all(os.path.exists(os.path.join(base, f)) for f in ["seed_inventory.json", "seed_products.json"])

def check_policies():
    d = os.path.join(os.path.dirname(__file__), "..", "app", "data", "sample_policies")
    return os.path.exists(d) and len([f for f in os.listdir(d) if f.endswith(".md")]) >= 3


def main():
    print("=" * 60)
    print("  FreshOps AI — Phase 1 Validation")
    print("=" * 60)

    print("\n📁 Local Files:")
    check("Seed data files", check_local)
    check("Policy documents (3+)", check_policies)

    print("\n☁️  BigQuery:")
    check("Datasets exist", check_bq_datasets)
    check("All tables created", check_bq_tables)
    check("Data loaded", check_bq_data)

    print("\n🪣 Cloud Storage:")
    check("Buckets created", check_gcs)

    print(f"\n{'=' * 60}")
    print(f"  {PASSED}/{PASSED+FAILED} checks passed")
    print(f"{'=' * 60}\n")
    sys.exit(0 if FAILED == 0 else 1)


if __name__ == "__main__":
    main()
