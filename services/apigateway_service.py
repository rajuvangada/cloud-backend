def calculate_apigateway_cost(body: dict) -> dict:
    """Calculate API Gateway REST/HTTP API costs."""
    requests = float(body.get("usage", 1.0)) # in millions of requests
    region = body.get("region", "ap-south-1")
    rate_per_million = 3.5000

    total_cost = requests * rate_per_million

    return {
        "service": "api-gateway",
        "resource": "rest-api",
        "region": region,
        "cost_breakdown": {
            "requests_millions": requests,
            "rate_per_million": rate_per_million,
            "calculated_cost": round(total_cost, 4)
        },
        "total_cost": round(total_cost, 4),
        "estimated_cost": round(total_cost, 4),
        "currency": "USD",
        "source": "formula-calculator"
    }
