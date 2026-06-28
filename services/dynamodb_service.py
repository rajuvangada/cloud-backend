from services.pricing_service import get_aws_price, get_region_name
from cache.cache_service import get_cached_price, set_cached_price

# Provisioned capacity and storage rates default mappings (Mumbai region equivalents)
DYNAMODB_DEFAULTS = {
    "wcu_hour": 0.000771,  # Price per WCU-hour
    "rcu_hour": 0.000154,  # Price per RCU-hour
    "storage_gb_month": 0.285,  # Storage per GB-month
}

def get_dynamodb_rates(region_code: str) -> tuple:
    """Fetch DynamoDB WCU, RCU, and Storage rates. Returns ((wcu, rcu, storage), source)."""
    # 1. Check cache
    cached_wcu = get_cached_price("dynamodb", "wcu_hour", region_code)
    cached_rcu = get_cached_price("dynamodb", "rcu_hour", region_code)
    cached_storage = get_cached_price("dynamodb", "storage_gb", region_code)
    
    if cached_wcu is not None and cached_rcu is not None and cached_storage is not None:
        return (cached_wcu, cached_rcu, cached_storage), "cache"

    # 2. Try AWS Pricing queries (otherwise fallback)
    region_name = get_region_name(region_code)
    try:
        # WCU Price Lookup
        wcu_filters = [
            {"Type": "TERM_MATCH", "Field": "location", "Value": region_name},
            {"Type": "TERM_MATCH", "Field": "group", "Value": "DynamoDB-WriteCapacityUnits"}
        ]
        wcu_price = get_aws_price("AmazonDynamoDB", wcu_filters)
        
        # RCU Price Lookup
        rcu_filters = [
            {"Type": "TERM_MATCH", "Field": "location", "Value": region_name},
            {"Type": "TERM_MATCH", "Field": "group", "Value": "DynamoDB-ReadCapacityUnits"}
        ]
        rcu_price = get_aws_price("AmazonDynamoDB", rcu_filters)
        
        # Storage Price Lookup
        storage_filters = [
            {"Type": "TERM_MATCH", "Field": "location", "Value": region_name},
            {"Type": "TERM_MATCH", "Field": "group", "Value": "DynamoDB-Storage"}
        ]
        storage_price = get_aws_price("AmazonDynamoDB", storage_filters)
        
        if wcu_price is not None and rcu_price is not None and storage_price is not None:
            set_cached_price("dynamodb", "wcu_hour", region_code, wcu_price)
            set_cached_price("dynamodb", "rcu_hour", region_code, rcu_price)
            set_cached_price("dynamodb", "storage_gb", region_code, storage_price)
            return (wcu_price, rcu_price, storage_price), "aws-pricing-api"
    except Exception as e:
        print(f"⚠️ DynamoDB pricing fetch failed: {e}")

    # 3. Fallback
    return (
        DYNAMODB_DEFAULTS["wcu_hour"],
        DYNAMODB_DEFAULTS["rcu_hour"],
        DYNAMODB_DEFAULTS["storage_gb_month"]
    ), "local-fallback"

def calculate_dynamodb_cost(body: dict) -> dict:
    """Calculate DynamoDB Provisioned capacity and monthly storage cost."""
    wcu = float(body.get("wcu", 5)) # Provisioned Write Capacity (default 5 WCU)
    rcu = float(body.get("rcu", 5)) # Provisioned Read Capacity (default 5 RCU)
    storage_gb = float(body.get("storageGB", 10)) # Table size in GB (default 10 GB)
    usage_hours = float(body.get("usage", 720)) # Runtime hours (default 720 hours = 1 month)
    region = body.get("region", "ap-south-1")

    # Fetch rates
    (wcu_rate, rcu_rate, storage_rate_gb_month), source = get_dynamodb_rates(region)

    # 1. Capacity calculations
    wcu_cost = wcu * wcu_rate * usage_hours
    rcu_cost = rcu * rcu_rate * usage_hours

    # 2. Storage calculations
    storage_cost = storage_gb * storage_rate_gb_month * (usage_hours / 720.0)

    total_cost = wcu_cost + rcu_cost + storage_cost

    return {
        "service": "dynamodb",
        "resource": f"wcu{wcu}-rcu{rcu}-st{storage_gb}gb",
        "region": region,
        "cost_breakdown": {
            "write_capacity_cost": round(wcu_cost, 4),
            "read_capacity_cost": round(rcu_cost, 4),
            "storage_cost": round(storage_cost, 4)
        },
        "total_cost": round(total_cost, 4),
        "currency": "USD",
        "source": source
    }
