from services.pricing_service import get_aws_price, get_region_name
from cache.cache_service import get_cached_price, set_cached_price

# S3 standard tier defaults (per GB-month)
S3_FALLBACKS = {
    "ap-south-1": 0.0230,
    "us-east-1": 0.0230,
    "us-west-2": 0.0230,
    "eu-west-1": 0.0230,
}

def get_s3_storage_rate(region_code: str) -> tuple:
    """Get S3 standard storage rate per GB. Returns (price, source)."""
    # 1. Read Cache
    cached_price = get_cached_price("s3", "standard_gb", region_code)
    if cached_price is not None:
        return cached_price, "cache"

    # 2. Query AWS Billing API
    region_name = get_region_name(region_code)
    filters = [
        {"Type": "TERM_MATCH", "Field": "location", "Value": region_name},
        {"Type": "TERM_MATCH", "Field": "volumeType", "Value": "Standard"},
        {"Type": "TERM_MATCH", "Field": "storageClass", "Value": "General Purpose"}
    ]

    price = get_aws_price("AmazonS3", filters)
    if price is not None:
        set_cached_price("s3", "standard_gb", region_code, price)
        return price, "aws-pricing-api"

    # 3. Fallback
    fallback_price = S3_FALLBACKS.get(region_code, 0.0230)
    return fallback_price, "local-fallback"

def calculate_s3_cost(body: dict) -> dict:
    """Calculate S3 monthly storage cost."""
    storage_gb = float(body.get("storageGB") or body.get("usage", 100)) # default 100 GB
    region = body.get("region", "ap-south-1")

    price_per_gb, source = get_s3_storage_rate(region)
    total_cost = price_per_gb * storage_gb

    return {
        "service": "s3",
        "resource": "standard-storage",
        "region": region,
        "cost_breakdown": {
            "storage_gb": storage_gb,
            "rate_per_gb": price_per_gb,
            "storage_cost": round(total_cost, 4)
        },
        "total_cost": round(total_cost, 4),
        "currency": "USD",
        "source": source
    }
