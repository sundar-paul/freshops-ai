"""FreshOps AI — Application Configuration."""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    GCP_PROJECT_ID: str = "freshops-ai-project"
    GCP_LOCATION: str = "europe-west2"
    GCP_REGION: str = "europe-west2"

    BQ_DATASET_INVENTORY: str = "inventory"
    BQ_DATASET_SALES: str = "sales"
    BQ_DATASET_OPERATIONS: str = "operations"

    GCS_BUCKET_POLICIES: str = "freshops-policy-docs"
    GCS_BUCKET_PRODUCTS: str = "freshops-product-catalog"
    GCS_BUCKET_IMAGES: str = "freshops-shelf-images"

    POLICY_DATASTORE_ID: str = "freshops-policies-ds"
    PRODUCT_DATASTORE_ID: str = "freshops-products-ds"

    DEFAULT_STORE_ID: str = "STORE-0142"
    MAX_MARKDOWN_DISCOUNT: int = 75
    SAFETY_STOCK_MULTIPLIER: float = 1.5

    AGENT_ENGINE_RESOURCE_ID: str = ""
    AGENT_ENGINE_ENDPOINT: str = ""

    LOG_LEVEL: str = "INFO"
    ENABLE_CLOUD_LOGGING: bool = True
    ENABLE_CLOUD_TRACE: bool = True

    @property
    def policy_datastore_path(self) -> str:
        return (
            f"projects/{self.GCP_PROJECT_ID}/locations/global"
            f"/collections/default_collection/dataStores/{self.POLICY_DATASTORE_ID}"
        )

    @property
    def product_datastore_path(self) -> str:
        return (
            f"projects/{self.GCP_PROJECT_ID}/locations/global"
            f"/collections/default_collection/dataStores/{self.PRODUCT_DATASTORE_ID}"
        )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
