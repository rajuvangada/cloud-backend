from services.pricing_service import get_aws_price, get_region_name
from cache.cache_service import get_cached_price, set_cached_price

DOCUMENTDB_FALLBACKS = {
    "db.t3.medium": 0.0780,
    "db.r5.large": 0.2770,
}

def get_documentdb_rate(instance_type: str, region_code: str) -> tuple:
    """Fetch DocumentDB instance hourly rate. Returns (price, source)."""
    cached_price = get_cached_price("documentdb", instance_type, region_code)
    if cached_price is not None:
        return cached_price, "cache"

    region_name = get_region_name(region_code)
    filters = [
        {"Type": "TERM_MATCH", "Field": "location", "Value": region_name},
        {"Type": "TERM_MATCH", "Field": "instanceType", "Value": instance_type}
    ]

    price = get_aws_price("AmazonDocDB", filters)
    if price is not None:
        set_cached_price("documentdb", instance_type, region_code, price)
        return price, "aws-pricing-api"

    fallback = DOCUMENTDB_FALLBACKS.get(instance_type, 0.0770)
    return fallback, "local-fallback"

def calculate_documentdb_cost(body: dict) -> dict:
    """Calculate DocumentDB running costs."""
    instance_type = body.get("resource", "db.t3.medium")
    hours = float(body.get("usage", 720))
    region = body.get("region", "ap-south-1")

    rate, source = get_documentdb_rate(instance_type, region)
    total_cost = rate * hours

    return {
        "service": "documentdb",
        "resource": instance_type,
        "region": region,
        "cost_breakdown": {
            "instance_type": instance_type,
            "hourly_rate": rate,
            "calculated_cost": round(total_cost, 4)
        },
        "total_cost": round(total_cost, 4),
        "estimated_cost": round(total_cost, 4),
        "currency": "USD",
        "source": source
    }
