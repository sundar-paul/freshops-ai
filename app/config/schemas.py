"""FreshOps AI — Data Schemas for tool I/O validation."""

from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum
from typing import Optional


class ProductCategory(str, Enum):
    FRUIT = "fruit"
    VEGETABLES = "vegetables"
    BAKERY = "bakery"
    DELI = "deli"
    SALADS = "salads"


class QualityStatus(str, Enum):
    GOOD = "good"
    WATCH = "watch"
    MARKDOWN = "markdown"
    REMOVE = "remove"


class WasteReason(str, Enum):
    EXPIRED = "expired"
    QUALITY_DECLINE = "quality_decline"
    DAMAGED = "damaged"
    OVERSTOCK = "overstock"
    TEMPERATURE_BREACH = "temperature_breach"
    RECALL = "recall"


class MarkdownReason(str, Enum):
    APPROACHING_EXPIRY = "approaching_expiry"
    QUALITY_DECLINE = "quality_decline"
    OVERSTOCK = "overstock"
    DAMAGED_PACKAGING = "damaged_packaging"


class StockLevel(BaseModel):
    product_name: str
    current_quantity: float
    unit: str
    shelf_life_remaining_days: int
    last_delivery_date: Optional[datetime] = None
    storage_location: str = "shelf"
    retail_price_per_unit: float = 0.0


class StockQueryResult(BaseModel):
    stock_levels: list[StockLevel]
    total_items: int
    store_id: str
    queried_at: datetime = Field(default_factory=datetime.utcnow)


class SalesVelocity(BaseModel):
    product_name: str
    avg_daily_units: float
    std_dev: float = 0.0
    peak_daily: float = 0.0
    min_daily: float = 0.0
    peak_day_of_week: str = ""


class QualityAssessmentItem(BaseModel):
    product_name: str
    status: QualityStatus
    confidence: float = Field(ge=0.0, le=1.0)
    notes: str = ""


class MarkdownRequest(BaseModel):
    store_id: str
    product_name: str
    discount_percentage: int = Field(ge=10, le=75)
    reason: MarkdownReason


class MarkdownResult(BaseModel):
    success: bool
    markdown_id: str = ""
    product: str = ""
    discount_percentage: int = 0
    status: str = "pending_approval"
    message: str = ""


class WasteSummaryItem(BaseModel):
    category: str
    item_count: int
    total_retail_value: float
    total_cost_value: float
    reasons: str = ""


class OrderRecommendation(BaseModel):
    product_name: str
    recommended_quantity: float
    unit: str
    current_stock: float = 0.0
    avg_daily_sales: float = 0.0
    reasoning: str = ""
    adjustment_factors: dict = Field(default_factory=dict)
    confidence: float = Field(ge=0.0, le=1.0, default=0.8)
