def calculate_route53_cost(body: dict) -> dict:
    """Calculate Route 53 hosted zones and query costs."""
    hosted_zones = float(body.get("hosted_zones", 1.0))
    queries_millions = float(body.get("usage", 0.0))
    region = body.get("region", "ap-south-1")

    zone_rate = 0.5000 # $0.50 per hosted zone
    query_rate = 0.4000 # $0.40 per million queries

    zone_cost = hosted_zones * zone_rate
    query_cost = queries_millions * query_rate
    total_cost = zone_cost + query_cost

    return {
        "service": "route53",
        "resource": "hosted-zones-and-queries",
        "region": region,
        "cost_breakdown": {
            "hosted_zones": hosted_zones,
            "queries_millions": queries_millions,
            "calculated_cost": round(total_cost, 4)
        },
        "total_cost": round(total_cost, 4),
        "estimated_cost": round(total_cost, 4),
        "currency": "USD",
        "source": "formula-calculator"
    }
