"""FreshOps AI — Weather & External Signal Tools."""

from google.adk.tools import ToolContext
import json


# Store location coordinates for weather lookups
STORE_LOCATIONS = {
    "STORE-0142": {"name": "Leeds Kirkstall", "lat": 53.8067, "lon": -1.5854},
    "STORE-0087": {"name": "Manchester Trafford", "lat": 53.4631, "lon": -2.2714},
    "STORE-0215": {"name": "Bristol Bedminster", "lat": 51.4370, "lon": -2.5970},
}

# Demand impact multipliers by weather condition
WEATHER_DEMAND_IMPACT = {
    "hot": {  # >25°C
        "fruit": 1.30, "vegetables": 0.90, "salads": 1.40,
        "bakery": 0.90, "deli": 1.20, "bbq": 1.50,
    },
    "warm": {  # 20-25°C
        "fruit": 1.15, "vegetables": 0.95, "salads": 1.20,
        "bakery": 1.00, "deli": 1.10, "bbq": 1.25,
    },
    "mild": {  # 10-20°C
        "fruit": 1.00, "vegetables": 1.00, "salads": 1.00,
        "bakery": 1.00, "deli": 1.00, "bbq": 1.00,
    },
    "cold": {  # <10°C
        "fruit": 0.90, "vegetables": 1.15, "salads": 0.75,
        "bakery": 1.10, "deli": 0.90, "bbq": 0.60,
    },
    "rain": {
        "fruit": 0.90, "vegetables": 1.05, "salads": 0.85,
        "bakery": 1.05, "deli": 0.95, "bbq": 0.50,
    },
}


def get_weather_forecast(
    store_id: str,
    days_ahead: int,
    tool_context: ToolContext,
) -> dict:
    """Get weather forecast and its impact on produce demand for a store location.

    Args:
        store_id: The store identifier (e.g., 'STORE-0142').
        days_ahead: Number of days to forecast (1-7).

    Returns:
        dict with weather conditions, temperatures, and demand impact
        multipliers by product category.
    """
    location = STORE_LOCATIONS.get(store_id)
    if not location:
        return {"error": f"Unknown store: {store_id}. Known stores: {list(STORE_LOCATIONS.keys())}"}

    # In production, this would call a weather API (OpenWeatherMap, Met Office, etc.)
    # For development, we provide structured mock data that demonstrates the tool's
    # integration with the agent's reasoning pipeline.
    #
    # The agent also has access to Google Search grounding for real weather data.

    mock_forecast = {
        "location": location["name"],
        "store_id": store_id,
        "coordinates": {"lat": location["lat"], "lon": location["lon"]},
        "forecast_days": [],
    }

    # Generate realistic-looking forecast
    import random
    from datetime import datetime, timedelta

    random.seed(hash(store_id + str(days_ahead)))
    base_temp = random.choice([8, 12, 16, 20, 24, 28])

    for day in range(min(days_ahead, 7)):
        date = (datetime.utcnow() + timedelta(days=day + 1)).strftime("%Y-%m-%d")
        temp = base_temp + random.randint(-3, 3)
        rain_chance = random.randint(10, 80)

        if temp >= 25:
            condition = "hot"
        elif temp >= 20:
            condition = "warm"
        elif temp >= 10:
            condition = "mild"
        else:
            condition = "cold"

        if rain_chance > 60:
            condition = "rain"

        demand_impact = WEATHER_DEMAND_IMPACT.get(condition, WEATHER_DEMAND_IMPACT["mild"])

        mock_forecast["forecast_days"].append({
            "date": date,
            "temperature_high_c": temp,
            "temperature_low_c": temp - random.randint(5, 10),
            "condition": condition,
            "rain_probability_pct": rain_chance,
            "demand_multipliers": demand_impact,
            "recommendation": _weather_recommendation(condition, temp),
        })

    tool_context.state["last_weather_forecast"] = {
        "store_id": store_id,
        "primary_condition": mock_forecast["forecast_days"][0]["condition"],
    }

    return mock_forecast


def _weather_recommendation(condition: str, temp: int) -> str:
    """Generate ordering recommendation based on weather."""
    recommendations = {
        "hot": f"Hot weather ({temp}°C) — increase salads +40%, fruit +30%, BBQ lines +50%. Reduce root veg -20%.",
        "warm": f"Warm weather ({temp}°C) — increase salads +20%, fruit +15%. Good for BBQ range.",
        "mild": f"Mild weather ({temp}°C) — standard ordering levels. No weather adjustment needed.",
        "cold": f"Cold weather ({temp}°C) — increase root veg +25%, soup packs +40%. Reduce salads -25%.",
        "rain": f"Rain expected — reduce salads -15%, increase comfort food +20%. Expect lower footfall.",
    }
    return recommendations.get(condition, "Standard ordering levels.")
