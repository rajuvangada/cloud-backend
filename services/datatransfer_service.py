def calculate_datatransfer_cost(body: dict) -> dict:
    """
    Tier 2 calculator for AWS Data Transfer.
    Formula: usage (GB) * rate ($0.09 per GB out).
    """
    usage = float(body.get("usage", 100.0))
    resource = body.get("resource", "Internet Data Transfer Out")
    region = body.get("region", "ap-south-1")
    rate = 0.09
    cost = usage * rate
    
    return {
        "service": "datatransfer",
        "resource": resource,
        "region": region,
        "cost_breakdown": {
            "data_transferred_gb": usage,
            "rate_per_gb": rate,
            "data_transfer_cost": round(cost, 4)
        },
        "total_cost": round(cost, 4),
        "currency": "USD",
        "source": "formula-preset"
    }
