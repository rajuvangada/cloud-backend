from services.pricing_service import get_aws_price, get_region_name
from cache.cache_service import get_cached_price, set_cached_price

REDSHIFT_FALLBACKS = {
    "dc2.large": 0.2500,
    "ra3.xlplus": 1.0800,
    "ra3.4xlarge": 3.2600,
}

def get_redshift_rate(node_type: str, region_code: str) -> tuple:
    """Fetch Redshift node hourly rate. Returns (price, source)."""
    cached_price = get_cached_price("redshift", node_type, region_code)
    if cached_price is not None:
        return cached_price, "cache"

    region_name = get_region_name(region_code)
    filters = [
        {"Type": "TERM_MATCH", "Field": "location", "Value": region_name},
        {"Type": "TERM_MATCH", "Field": "instanceType", "Value": node_type},
        {"Type": "TERM_MATCH", "Field": "productFamily", "Value": "Database Instance"}
    ]

    price = get_aws_price("AmazonRedshift", filters)
    if price is not None:
        set_cached_price("redshift", node_type, region_code, price)
        return price, "aws-pricing-api"

    fallback = REDSHIFT_FALLBACKS.get(node_type, 0.2500)
    return fallback, "local-fallback"

def calculate_redshift_cost(body: dict) -> dict:
    """Calculate Redshift running costs."""
    node_type = body.get("resource", "dc2.large")
    nodes_count = float(body.get("nodes", 1))
    hours = float(body.get("usage", 720))
    region = body.get("region", "ap-south-1")

    rate, source = get_redshift_rate(node_type, region)
    total_cost = nodes_count * rate * hours

    return {
        "service": "redshift",
        "resource": node_type,
        "region": region,
        "cost_breakdown": {
            "node_type": node_type,
            "nodes_count": nodes_count,
            "hourly_rate": rate,
            "calculated_cost": round(total_cost, 4)
        },
        "total_cost": round(total_cost, 4),
        "estimated_cost": round(total_cost, 4),
        "currency": "USD",
        "source": source
    }
