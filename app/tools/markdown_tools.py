"""FreshOps AI — Markdown & Pricing Tools."""

from google.adk.tools import ToolContext
from datetime import datetime


def trigger_markdown(
    store_id: str,
    product_name: str,
    discount_percentage: int,
    reason: str,
    tool_context: ToolContext,
) -> dict:
    """Initiate a markdown (price reduction) for a product.

    Args:
        store_id: The store identifier.
        product_name: Name of the product to markdown.
        discount_percentage: The discount to apply (10, 25, 30, 50, 75).
        reason: Reason for markdown ('approaching_expiry', 'quality_decline',
                'overstock', 'damaged_packaging').

    Returns:
        dict confirming markdown request with status and reference ID.
    """
    allowed_discounts = [10, 25, 30, 50, 75]
    if discount_percentage not in allowed_discounts:
        return {"success": False, "error": f"Discount must be one of {allowed_discounts}"}

    markdown_id = f"MD-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
    needs_approval = discount_percentage > 50

    result = {
        "success": True,
        "markdown_id": markdown_id,
        "product": product_name,
        "store_id": store_id,
        "discount_percentage": discount_percentage,
        "reason": reason,
        "status": "pending_approval" if needs_approval else "auto_approved",
        "message": (
            f"Markdown of {discount_percentage}% requested for {product_name}. "
            f"{'Awaiting manager approval.' if needs_approval else 'Auto-approved.'} "
            f"Reference: {markdown_id}"
        ),
    }

    markdowns = tool_context.state.get("session_markdowns", [])
    markdowns.append(markdown_id)
    tool_context.state["session_markdowns"] = markdowns

    return result


def get_markdown_rules(
    product_category: str,
    tool_context: ToolContext,
) -> dict:
    """Get the markdown rules and thresholds for a product category.

    Args:
        product_category: The produce category (e.g., 'fruit', 'bakery').

    Returns:
        dict with markdown tiers, timing rules, and approval requirements.
    """
    rules = {
        "fruit": {
            "tiers": [
                {"days_before_expiry": 2, "discount": 30, "auto_approve": True},
                {"days_before_expiry": 1, "discount": 50, "auto_approve": True},
                {"days_before_expiry": 0, "discount": 75, "auto_approve": False},
            ],
            "max_discount": 75,
            "manager_approval_above": 50,
        },
        "vegetables": {
            "tiers": [
                {"days_before_expiry": 2, "discount": 30, "auto_approve": True},
                {"days_before_expiry": 1, "discount": 50, "auto_approve": True},
                {"days_before_expiry": 0, "discount": 75, "auto_approve": False},
            ],
            "max_discount": 75,
            "manager_approval_above": 50,
        },
        "bakery": {
            "tiers": [
                {"hours_before_close": 4, "discount": 25, "auto_approve": True},
                {"hours_before_close": 2, "discount": 50, "auto_approve": True},
            ],
            "max_discount": 50,
            "manager_approval_above": 50,
        },
        "deli": {
            "tiers": [
                {"hours_before_expiry": 3, "discount": 30, "auto_approve": True},
                {"hours_before_expiry": 1, "discount": 50, "auto_approve": True},
            ],
            "max_discount": 50,
            "manager_approval_above": 30,
        },
    }

    default_rules = {
        "tiers": [
            {"days_before_expiry": 3, "discount": 25, "auto_approve": True},
            {"days_before_expiry": 1, "discount": 50, "auto_approve": False},
        ],
        "max_discount": 50,
        "manager_approval_above": 30,
    }

    category_rules = rules.get(product_category.lower(), default_rules)
    return {"category": product_category, "rules": category_rules}
