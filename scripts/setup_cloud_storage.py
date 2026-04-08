"""FreshOps AI — Cloud Storage Setup. Creates buckets and uploads sample docs."""

import os, glob
from dotenv import load_dotenv
from google.cloud import storage
from google.api_core.exceptions import Conflict

load_dotenv()
PROJECT = os.getenv("GCP_PROJECT_ID", "freshops-ai-project")
LOCATION = os.getenv("GCP_LOCATION", "europe-west2")
BASE = os.path.join(os.path.dirname(__file__), "..")

BUCKETS = [
    {"name": os.getenv("GCS_BUCKET_POLICIES", f"{PROJECT}-policy-docs"), "dir": "app/data/sample_policies"},
    {"name": os.getenv("GCS_BUCKET_PRODUCTS", f"{PROJECT}-product-catalog"), "file": "app/data/seed_products.json"},
    {"name": os.getenv("GCS_BUCKET_IMAGES", f"{PROJECT}-shelf-images"), "dir": "app/data/sample_images"},
]


def main():
    print("=" * 60)
    print("  FreshOps AI — Cloud Storage Setup")
    print("=" * 60)
    client = storage.Client(project=PROJECT)

    for cfg in BUCKETS:
        try:
            bucket = client.create_bucket(cfg["name"], location=LOCATION)
            print(f"   ✅ Created: gs://{cfg['name']}")
        except Conflict:
            bucket = client.bucket(cfg["name"])
            print(f"   ⚠️  Exists: gs://{cfg['name']}")

        if "dir" in cfg:
            local_dir = os.path.join(BASE, cfg["dir"])
            if os.path.exists(local_dir):
                for fp in glob.glob(os.path.join(local_dir, "**/*"), recursive=True):
                    if os.path.isfile(fp):
                        blob_name = os.path.relpath(fp, local_dir)
                        bucket.blob(blob_name).upload_from_filename(fp)
                        print(f"      📄 {blob_name}")

        if "file" in cfg:
            fp = os.path.join(BASE, cfg["file"])
            if os.path.exists(fp):
                bucket.blob(os.path.basename(fp)).upload_from_filename(fp)
                print(f"      📄 {os.path.basename(fp)}")

    print(f"\n✅ Cloud Storage setup complete\n")


if __name__ == "__main__":
    main()
