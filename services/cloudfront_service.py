def calculate_cloudfront_cost(body: dict) -> dict:
    """Calculate CloudFront data transfer costs."""
    data_transfer_gb = float(body.get("usage", 100.0)) # in GBs
    region = body.get("region", "ap-south-1")
    rate_per_gb = 0.0850

    total_cost = data_transfer_gb * rate_per_gb

    return {
        "service": "cloudfront",
        "resource": "data-transfer-out",
        "region": region,
        "cost_breakdown": {
            "data_transfer_gb": data_transfer_gb,
            "rate_per_gb": rate_per_gb,
            "calculated_cost": round(total_cost, 4)
        },
        "total_cost": round(total_cost, 4),
        "estimated_cost": round(total_cost, 4),
        "currency": "USD",
        "source": "formula-calculator"
    }
