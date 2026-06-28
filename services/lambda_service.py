from services.pricing_service import get_aws_price, get_region_name
from cache.cache_service import get_cached_price, set_cached_price

# Lambda pricing standard rates
LAMBDA_REQUEST_RATE_PER_MILLION = 0.20
LAMBDA_GB_SEC_COMPUTE_RATE = 0.0000166667

def get_lambda_compute_rate(region_code: str) -> tuple:
    """Get Lambda GB-second rate. Returns (price, source)."""
    # 1. Read Cache
    cached_price = get_cached_price("lambda", "gb_second", region_code)
    if cached_price is not None:
        return cached_price, "cache"

    # 2. Query AWS Billing API
    region_name = get_region_name(region_code)
    filters = [
        {"Type": "TERM_MATCH", "Field": "location", "Value": region_name},
        {"Type": "TERM_MATCH", "Field": "group", "Value": "AWS-Lambda-Duration"}
    ]

    price = get_aws_price("AWSLambda", filters)
    if price is not None:
        set_cached_price("lambda", "gb_second", region_code, price)
        return price, "aws-pricing-api"

    # 3. Fallback to default
    return LAMBDA_GB_SEC_COMPUTE_RATE, "local-fallback"

def calculate_lambda_cost(body: dict) -> dict:
    """
    Calculate AWS Lambda monthly run costs.
    Inputs:
        usage: number of total requests
        duration_ms: avg running duration in milliseconds
        memory_mb: memory configuration size
    """
    requests = int(body.get("requests") or body.get("usage", 1000000)) # default 1,000,000 requests
    region = body.get("region", "ap-south-1")

    # Fetch compute price per GB-sec
    compute_rate, source = get_lambda_compute_rate(region)

    # 1. Calculate Request cost
    requests_cost = (requests / 1000000.0) * LAMBDA_REQUEST_RATE_PER_MILLION

    # 2. Calculate Compute cost (GB-seconds)
    if "gbSeconds" in body:
        gb_seconds = float(body["gbSeconds"])
    else:
        duration_ms = float(body.get("duration_ms", 200)) # default 200ms
        memory_mb = float(body.get("memory_mb", 512)) # default 512MB RAM
        gb_seconds = requests * (duration_ms / 1000.0) * (memory_mb / 1024.0)

    compute_cost = gb_seconds * compute_rate

    total_cost = requests_cost + compute_cost

    return {
        "service": "lambda",
        "resource": f"{memory_mb}MB-Lambda",
        "region": region,
        "cost_breakdown": {
            "requests_count": requests,
            "requests_cost": round(requests_cost, 6),
            "compute_gb_seconds": round(gb_seconds, 2),
            "compute_cost": round(compute_cost, 6)
        },
        "total_cost": round(total_cost, 6),
        "currency": "USD",
        "source": source
    }
