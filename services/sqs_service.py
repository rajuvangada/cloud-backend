def calculate_sqs_cost(body: dict) -> dict:
    """Calculate SQS request costs."""
    requests_millions = float(body.get("usage", 1.0))
    region = body.get("region", "ap-south-1")
    rate_per_million = 0.4000

    total_cost = requests_millions * rate_per_million

    return {
        "service": "sqs",
        "resource": "queue-requests",
        "region": region,
        "cost_breakdown": {
            "requests_millions": requests_millions,
            "rate_per_million": rate_per_million,
            "calculated_cost": round(total_cost, 4)
        },
        "total_cost": round(total_cost, 4),
        "estimated_cost": round(total_cost, 4),
        "currency": "USD",
        "source": "formula-calculator"
    }
