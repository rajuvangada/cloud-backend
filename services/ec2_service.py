from services.pricing_service import get_aws_price, get_region_name
from cache.cache_service import get_cached_price, set_cached_price

# Local fallbacks for offline testing or lookups errors
EC2_FALLBACKS = {
    "t2.micro": 0.0116,
    "t2.small": 0.0230,
    "t3.micro": 0.0104,
}

def get_ec2_hourly_rate(instance_type: str, region_code: str) -> tuple:
    """Fetch EC2 instance rate. Returns (price, source)."""
    # 1. Read Cache
    cached_price = get_cached_price("ec2", instance_type, region_code)
    if cached_price is not None:
        return cached_price, "cache"

    # 2. Query AWS Billing API
    region_name = get_region_name(region_code)
    filters = [
        {"Type": "TERM_MATCH", "Field": "instanceType", "Value": instance_type},
        {"Type": "TERM_MATCH", "Field": "location", "Value": region_name},
        {"Type": "TERM_MATCH", "Field": "operatingSystem", "Value": "Linux"},
        {"Type": "TERM_MATCH", "Field": "tenancy", "Value": "Shared"},
        {"Type": "TERM_MATCH", "Field": "preInstalledSw", "Value": "NA"},
        {"Type": "TERM_MATCH", "Field": "capacitystatus", "Value": "Used"}
    ]

    price = get_aws_price("AmazonEC2", filters)
    if price is not None:
        # Cache fresh pricing
        set_cached_price("ec2", instance_type, region_code, price)
        return price, "aws-pricing-api"

    # 3. Fallback
    fallback_price = EC2_FALLBACKS.get(instance_type, 0.0116)
    return fallback_price, "local-fallback"

def calculate_ec2_cost(body: dict) -> dict:
    """Calculate EC2 run rate cost."""
    instance_type = body.get("resource", "t3.micro")
    usage_hours = float(body.get("usage", 720)) # default 720 hours (1 month)
    region = body.get("region", "ap-south-1")

    hourly_rate, source = get_ec2_hourly_rate(instance_type, region)
    total_cost = hourly_rate * usage_hours

    return {
        "service": "ec2",
        "resource": instance_type,
        "region": region,
        "cost_breakdown": {
            "compute": round(total_cost, 4)
        },
        "total_cost": round(total_cost, 4),
        "currency": "USD",
        "source": source
    }
