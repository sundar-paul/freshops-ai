"""FreshOps AI — Reporting & Formatting Tools."""

from google.adk.tools import ToolContext
from datetime import datetime


def format_report(
    report_type: str,
    data: dict,
    store_id: str,
    tool_context: ToolContext,
) -> dict:
    """Format raw data into a structured report with sections and recommendations.

    Args:
        report_type: Type of report ('waste_summary', 'markdown_efficiency',
                     'quality_summary', 'daily_dashboard').
        data: Raw data dict from other tool calls to format into a report.
        store_id: The store identifier.

    Returns:
        dict with formatted report sections, headline metrics, and recommendations.
    """
    report = {
        "report_type": report_type,
        "store_id": store_id,
        "generated_at": datetime.utcnow().isoformat(),
        "sections": [],
        "headline_metrics": {},
        "recommendations": [],
    }

    if report_type == "waste_summary":
        report["title"] = f"Daily Waste Summary — {store_id}"
        waste_data = data.get("waste_by_category", [])
        total_cost = sum(item.get("total_cost_value", 0) for item in waste_data)
        total_items = sum(item.get("item_count", 0) for item in waste_data)

        report["headline_metrics"] = {
            "total_cost_impact": f"£{total_cost:.2f}",
            "total_items_wasted": total_items,
            "worst_category": waste_data[0]["category"] if waste_data else "N/A",
        }

        report["sections"].append({
            "title": "Waste by Category",
            "type": "table",
            "data": waste_data,
        })

        if total_cost > 50:
            report["recommendations"].append(
                "Daily waste cost exceeds £50 target. Review ordering quantities for top waste categories."
            )
        if any(item.get("reasons", "").find("overstock") >= 0 for item in waste_data):
            report["recommendations"].append(
                "Overstock waste detected. Reduce order quantities for affected products."
            )

    elif report_type == "markdown_efficiency":
        report["title"] = f"Markdown Efficiency Report — {store_id}"
        sales = data.get("markdown_sales", [])
        waste = data.get("markdown_waste", [])

        total_markdown_revenue = sum(s.get("markdown_revenue", 0) for s in sales)
        total_markdown_sales = sum(s.get("markdown_sales", 0) for s in sales)
        total_wasted_after = sum(w.get("wasted_after_markdown", 0) for w in waste)

        sell_through = 0
        if total_markdown_sales + total_wasted_after > 0:
            sell_through = total_markdown_sales / (total_markdown_sales + total_wasted_after) * 100

        report["headline_metrics"] = {
            "sell_through_rate": f"{sell_through:.1f}%",
            "revenue_recovered": f"£{total_markdown_revenue:.2f}",
            "items_sold_on_markdown": total_markdown_sales,
            "items_wasted_despite_markdown": total_wasted_after,
        }

        report["sections"].append({"title": "Markdown Sales by Category", "type": "table", "data": sales})
        report["sections"].append({"title": "Post-Markdown Waste", "type": "table", "data": waste})

        if sell_through < 65:
            report["recommendations"].append(
                f"Sell-through rate ({sell_through:.1f}%) is below 65% target. "
                "Consider marking down earlier or with steeper initial discounts."
            )

    elif report_type == "quality_summary":
        report["title"] = f"Quality Assessment Summary — {store_id}"
        assessments = data.get("assessments", [])

        total = sum(a.get("assessment_count", 0) for a in assessments)
        markdown_count = sum(
            a.get("assessment_count", 0) for a in assessments if a.get("status") == "markdown"
        )
        remove_count = sum(
            a.get("assessment_count", 0) for a in assessments if a.get("status") == "remove"
        )

        report["headline_metrics"] = {
            "total_assessments": total,
            "items_marked_down": markdown_count,
            "items_removed": remove_count,
            "action_rate": f"{((markdown_count + remove_count) / total * 100) if total else 0:.1f}%",
        }

        report["sections"].append({"title": "Assessments by Status", "type": "table", "data": assessments})

    else:
        report["title"] = f"Report — {store_id}"
        report["sections"].append({"title": "Raw Data", "type": "json", "data": data})

    tool_context.state["last_report_type"] = report_type
    return report
