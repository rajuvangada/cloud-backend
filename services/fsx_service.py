from services.pricing_service import get_aws_price, get_region_name
from cache.cache_service import get_cached_price, set_cached_price

FSX_FALLBACKS = {
    "windows": 0.1300,
    "lustre": 0.0680,
    "ontap": 0.2200,
}

def get_fsx_rate(file_system_type: str, region_code: str) -> tuple:
    """Fetch FSx storage rate per GB-month. Returns (price, source)."""
    cached_price = get_cached_price("fsx", file_system_type, region_code)
    if cached_price is not None:
        return cached_price, "cache"

    region_name = get_region_name(region_code)
    filters = [
        {"Type": "TERM_MATCH", "Field": "location", "Value": region_name},
        {"Type": "TERM_MATCH", "Field": "deploymentOption", "Value": "Single-AZ"},
        {"Type": "TERM_MATCH", "Field": "storageType", "Value": "SSD"}
    ]

    price = get_aws_price("AmazonFSx", filters)
    if price is not None:
        set_cached_price("fsx", file_system_type, region_code, price)
        return price, "aws-pricing-api"

    fallback = FSX_FALLBACKS.get(file_system_type, 0.1300)
    return fallback, "local-fallback"

def calculate_fsx_cost(body: dict) -> dict:
    """Calculate FSx storage running costs."""
    file_system_type = body.get("resource", "windows")
    storage_gb = float(body.get("usage", 100))
    region = body.get("region", "ap-south-1")

    rate_per_gb, source = get_fsx_rate(file_system_type, region)
    total_cost = rate_per_gb * storage_gb

    return {
        "service": "fsx",
        "resource": file_system_type,
        "region": region,
        "cost_breakdown": {
            "file_system_type": file_system_type,
            "storage_gb": storage_gb,
            "rate_per_gb": rate_per_gb,
            "calculated_cost": round(total_cost, 4)
        },
        "total_cost": round(total_cost, 4),
        "estimated_cost": round(total_cost, 4),
        "currency": "USD",
        "source": source
    }
