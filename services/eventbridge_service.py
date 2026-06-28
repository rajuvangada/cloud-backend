def calculate_eventbridge_cost(body: dict) -> dict:
    """Calculate EventBridge custom event costs."""
    events_millions = float(body.get("usage", 1.0))
    region = body.get("region", "ap-south-1")
    rate_per_million = 1.0000

    total_cost = events_millions * rate_per_million

    return {
        "service": "eventbridge",
        "resource": "custom-events",
        "region": region,
        "cost_breakdown": {
            "events_millions": events_millions,
            "rate_per_million": rate_per_million,
            "calculated_cost": round(total_cost, 4)
        },
        "total_cost": round(total_cost, 4),
        "estimated_cost": round(total_cost, 4),
        "currency": "USD",
        "source": "formula-calculator"
    }
