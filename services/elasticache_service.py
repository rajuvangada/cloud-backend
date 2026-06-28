from services.pricing_service import get_aws_price, get_region_name
from cache.cache_service import get_cached_price, set_cached_price

ELASTICACHE_FALLBACKS = {
    "cache.t3.micro": 0.0170,
    "cache.t3.small": 0.0340,
    "cache.m5.large": 0.1560,
}

def get_elasticache_rate(node_type: str, region_code: str) -> tuple:
    """Fetch ElastiCache node hourly rate. Returns (price, source)."""
    cached_price = get_cached_price("elasticache", node_type, region_code)
    if cached_price is not None:
        return cached_price, "cache"

    region_name = get_region_name(region_code)
    filters = [
        {"Type": "TERM_MATCH", "Field": "location", "Value": region_name},
        {"Type": "TERM_MATCH", "Field": "instanceType", "Value": node_type},
        {"Type": "TERM_MATCH", "Field": "productFamily", "Value": "Cache Instance"}
    ]

    price = get_aws_price("AmazonElastiCache", filters)
    if price is not None:
        set_cached_price("elasticache", node_type, region_code, price)
        return price, "aws-pricing-api"

    fallback = ELASTICACHE_FALLBACKS.get(node_type, 0.0220)
    return fallback, "local-fallback"

def calculate_elasticache_cost(body: dict) -> dict:
    """Calculate ElastiCache running costs."""
    node_type = body.get("resource", "cache.t3.micro")
    hours = float(body.get("usage", 720))
    region = body.get("region", "ap-south-1")

    rate, source = get_elasticache_rate(node_type, region)
    total_cost = rate * hours

    return {
        "service": "elasticache",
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
