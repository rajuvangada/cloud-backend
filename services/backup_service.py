def calculate_backup_cost(body: dict) -> dict:
    """
    Tier 2 calculator for AWS Backup.
    Formula: usage (GB) * rate ($0.05 per GB-month).
    """
    usage = float(body.get("usage", 100.0))
    resource = body.get("resource", "Standard backup storage")
    region = body.get("region", "ap-south-1")
    rate = 0.05
    cost = usage * rate
    
    return {
        "service": "backup",
        "resource": resource,
        "region": region,
        "cost_breakdown": {
            "backup_storage_gb": usage,
            "rate_per_gb": rate,
            "backup_cost": round(cost, 4)
        },
        "total_cost": round(cost, 4),
        "currency": "USD",
        "source": "formula-preset"
    }
