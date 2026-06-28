from services.pricing_service import get_aws_price, get_region_name
from cache.cache_service import get_cached_price, set_cached_price

MEMORYDB_FALLBACKS = {
    "db.t4g.small": 0.0380,
    "db.r6g.large": 0.2830,
}

def get_memorydb_rate(node_type: str, region_code: str) -> tuple:
    """Fetch MemoryDB node hourly rate. Returns (price, source)."""
    cached_price = get_cached_price("memorydb", node_type, region_code)
    if cached_price is not None:
        return cached_price, "cache"

    region_name = get_region_name(region_code)
    filters = [
        {"Type": "TERM_MATCH", "Field": "location", "Value": region_name},
        {"Type": "TERM_MATCH", "Field": "instanceType", "Value": node_type}
    ]

    price = get_aws_price("AmazonMemoryDB", filters)
    if price is not None:
        set_cached_price("memorydb", node_type, region_code, price)
        return price, "aws-pricing-api"

    fallback = MEMORYDB_FALLBACKS.get(node_type, 0.0130)
    return fallback, "local-fallback"

def calculate_memorydb_cost(body: dict) -> dict:
    """Calculate MemoryDB running costs."""
    node_type = body.get("resource", "db.t4g.small")
    hours = float(body.get("usage", 720))
    region = body.get("region", "ap-south-1")

    rate, source = get_memorydb_rate(node_type, region)
    total_cost = rate * hours

    return {
        "service": "memorydb",
        "resource": node_type,
        "region": region,
        "cost_breakdown": {
            "node_type": node_type,
            "hourly_rate": rate,
            "calculated_cost": round(total_cost, 4)
        },
        "total_cost": round(total_cost, 4),
        "estimated_cost": round(total_cost, 4),
        "currency": "USD",
        "source": source
    }
