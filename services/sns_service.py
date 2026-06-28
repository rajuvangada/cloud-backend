def calculate_sns_cost(body: dict) -> dict:
    """Calculate SNS notification costs."""
    notifications_millions = float(body.get("usage", 1.0))
    region = body.get("region", "ap-south-1")
    rate_per_million = 0.5000

    total_cost = notifications_millions * rate_per_million

    return {
        "service": "sns",
        "resource": "notifications",
        "region": region,
        "cost_breakdown": {
            "notifications_millions": notifications_millions,
            "rate_per_million": rate_per_million,
            "calculated_cost": round(total_cost, 4)
        },
        "total_cost": round(total_cost, 4),
        "estimated_cost": round(total_cost, 4),
        "currency": "USD",
        "source": "formula-calculator"
    }
