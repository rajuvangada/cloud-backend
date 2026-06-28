from services.pricing_service import get_aws_price, get_region_name
from cache.cache_service import get_cached_price, set_cached_price

EBS_FALLBACKS = {
    "gp2": 0.1000,
    "gp3": 0.0800,
    "io1": 0.1250,
}

def get_ebs_rate(volume_type: str, region_code: str) -> tuple:
    """Fetch EBS volume storage rate per GB-month. Returns (price, source)."""
    cached_price = get_cached_price("ebs", volume_type, region_code)
    if cached_price is not None:
        return cached_price, "cache"

    region_name = get_region_name(region_code)
    filters = [
        {"Type": "TERM_MATCH", "Field": "location", "Value": region_name},
        {"Type": "TERM_MATCH", "Field": "volumeApiName", "Value": volume_type},
        {"Type": "TERM_MATCH", "Field": "productFamily", "Value": "Storage"}
    ]

    price = get_aws_price("AmazonEC2", filters)
    if price is not None:
        set_cached_price("ebs", volume_type, region_code, price)
        return price, "aws-pricing-api"

    fallback = EBS_FALLBACKS.get(volume_type, 0.1000)
    return fallback, "local-fallback"

def calculate_ebs_cost(body: dict) -> dict:
    """Calculate EBS monthly volume cost."""
    volume_type = body.get("resource", "gp2")
    storage_gb = float(body.get("usage", 100))
    region = body.get("region", "ap-south-1")

    rate_per_gb, source = get_ebs_rate(volume_type, region)
    total_cost = rate_per_gb * storage_gb

    response = {
        "service": "ebs",
        "resource": volume_type,
        "region": region,
        "cost_breakdown": {
            "volume_type": volume_type,
            "storage_gb": storage_gb,
            "rate_per_gb": rate_per_gb,
            "calculated_cost": round(total_cost, 4)
        },
        "total_cost": round(total_cost, 4),
        "estimated_cost": round(total_cost, 4),
        "currency": "USD",
        "source": source
    }
    return response
