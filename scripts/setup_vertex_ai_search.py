"""FreshOps AI — Vertex AI Search Setup. Creates datastores and indexes documents."""

import os
from dotenv import load_dotenv
from google.cloud import discoveryengine_v1 as discoveryengine
from google.api_core.exceptions import AlreadyExists

load_dotenv()
PROJECT = os.getenv("GCP_PROJECT_ID", "freshops-ai-project")
LOCATION = "global"
COLLECTION = "default_collection"
PARENT = f"projects/{PROJECT}/locations/{LOCATION}/collections/{COLLECTION}"

DATASTORES = [
    {
        "id": os.getenv("POLICY_DATASTORE_ID", "freshops-policies-ds"),
        "display": "FreshOps Policy Documents",
        "gcs": f"gs://{os.getenv('GCS_BUCKET_POLICIES', PROJECT + '-policy-docs')}/*",
    },
    {
        "id": os.getenv("PRODUCT_DATASTORE_ID", "freshops-products-ds"),
        "display": "FreshOps Product Catalog",
        "gcs": f"gs://{os.getenv('GCS_BUCKET_PRODUCTS', PROJECT + '-product-catalog')}/*",
    },
]


def main():
    print("=" * 60)
    print("  FreshOps AI — Vertex AI Search Setup")
    print("=" * 60)

    ds_client = discoveryengine.DataStoreServiceClient()
    doc_client = discoveryengine.DocumentServiceClient()
    engine_client = discoveryengine.EngineServiceClient()

    for cfg in DATASTORES:
        # Create datastore
        ds = discoveryengine.DataStore(
            display_name=cfg["display"],
            industry_vertical=discoveryengine.IndustryVertical.GENERIC,
            solution_types=[discoveryengine.SolutionType.SOLUTION_TYPE_SEARCH],
            content_config=discoveryengine.DataStore.ContentConfig.CONTENT_REQUIRED,
        )
        try:
            op = ds_client.create_data_store(parent=PARENT, data_store=ds, data_store_id=cfg["id"])
            print(f"   ⏳ Creating {cfg['id']}...")
            op.result(timeout=120)
            print(f"   ✅ Created")
        except AlreadyExists:
            print(f"   ⚠️  Exists: {cfg['id']}")

        # Import documents
        ds_name = f"{PARENT}/dataStores/{cfg['id']}"
        try:
            req = discoveryengine.ImportDocumentsRequest(
                parent=f"{ds_name}/branches/default_branch",
                gcs_source=discoveryengine.GcsSource(input_uris=[cfg["gcs"]]),
                reconciliation_mode=discoveryengine.ImportDocumentsRequest.ReconciliationMode.INCREMENTAL,
            )
            op = doc_client.import_documents(request=req)
            print(f"      ⏳ Importing from {cfg['gcs']}...")
            op.result(timeout=600)
            print(f"      ✅ Import complete")
        except Exception as e:
            print(f"      ⚠️  Import: {e}")

        # Create search engine
        engine = discoveryengine.Engine(
            display_name=f"{cfg['display']} Search",
            solution_type=discoveryengine.SolutionType.SOLUTION_TYPE_SEARCH,
            search_engine_config=discoveryengine.Engine.SearchEngineConfig(
                search_tier=discoveryengine.SearchTier.SEARCH_TIER_ENTERPRISE,
                search_add_ons=[discoveryengine.SearchAddOn.SEARCH_ADD_ON_LLM],
            ),
            data_store_ids=[cfg["id"]],
        )
        try:
            op = engine_client.create_engine(parent=PARENT, engine=engine, engine_id=f"{cfg['id']}-engine")
            op.result(timeout=120)
            print(f"      ✅ Search engine created")
        except AlreadyExists:
            print(f"      ⚠️  Engine exists")

    print(f"\n📋 Datastore paths for .env:")
    for cfg in DATASTORES:
        print(f"   {PARENT}/dataStores/{cfg['id']}")
    print(f"\n✅ Vertex AI Search setup complete\n")


if __name__ == "__main__":
    main()
