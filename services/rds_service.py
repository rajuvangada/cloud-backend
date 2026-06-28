from services.pricing_service import get_aws_price, get_region_name
from cache.cache_service import get_cached_price, set_cached_price

# RDS Standard fallback rates (PostgreSQL Single-AZ)
RDS_FALLBACKS = {
    "db.t3.micro": 0.0180,
    "db.t3.small": 0.0360,
    "db.t2.micro": 0.0170,
}

def get_rds_hourly_rate(instance_class: str, database_engine: str, region_code: str) -> tuple:
    """Fetch RDS instance hourly rate. Returns (price, source)."""
    cache_key = f"{instance_class}_{database_engine.lower()}"
    
    # 1. Read Cache
    cached_price = get_cached_price("rds", cache_key, region_code)
    if cached_price is not None:
        return cached_price, "cache"

    # 2. Query AWS Billing API
    region_name = get_region_name(region_code)
    filters = [
        {"Type": "TERM_MATCH", "Field": "instanceType", "Value": instance_class},
        {"Type": "TERM_MATCH", "Field": "location", "Value": region_name},
        {"Type": "TERM_MATCH", "Field": "databaseEngine", "Value": database_engine},
        {"Type": "TERM_MATCH", "Field": "licenseModel", "Value": "No license required"},
        {"Type": "TERM_MATCH", "Field": "deploymentOption", "Value": "Single-AZ"}
    ]

    price = get_aws_price("AmazonRDS", filters)
    if price is not None:
        set_cached_price("rds", cache_key, region_code, price)
        return price, "aws-pricing-api"

    # 3. Fallback
    fallback_price = RDS_FALLBACKS.get(instance_class, 0.0180)
    return fallback_price, "local-fallback"

def calculate_rds_cost(body: dict) -> dict:
    """Calculate RDS instance running costs."""
    instance_class = body.get("resource", "db.t3.micro")
    usage_hours = float(body.get("usage", 720)) # default 720 hours (1 month)
    database_engine = body.get("database_engine", "PostgreSQL")
    region = body.get("region", "ap-south-1")

    hourly_rate, source = get_rds_hourly_rate(instance_class, database_engine, region)
    total_cost = hourly_rate * usage_hours

    return {
        "service": "rds",
        "resource": instance_class,
        "region": region,
        "cost_breakdown": {
            "database_engine": database_engine,
            "hourly_rate": hourly_rate,
            "running_hours": usage_hours,
            "compute_cost": round(total_cost, 4)
        },
        "total_cost": round(total_cost, 4),
        "currency": "USD",
        "source": source
    }
