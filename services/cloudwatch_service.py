def calculate_cloudwatch_cost(body: dict) -> dict:
    """Calculate CloudWatch logs ingestion costs."""
    gb_ingested = float(body.get("usage", 100.0))
    region = body.get("region", "ap-south-1")
    rate_per_gb = 0.3000

    total_cost = gb_ingested * rate_per_gb

    return {
        "service": "cloudwatch",
        "resource": "logs-ingested",
        "region": region,
        "cost_breakdown": {
            "gb_ingested": gb_ingested,
            "rate_per_gb": rate_per_gb,
            "calculated_cost": round(total_cost, 4)
        },
        "total_cost": round(total_cost, 4),
        "estimated_cost": round(total_cost, 4),
        "currency": "USD",
        "source": "formula-calculator"
    }
