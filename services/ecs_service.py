from services.pricing_service import get_aws_price, get_region_name
from cache.cache_service import get_cached_price, set_cached_price

ECS_FALLBACKS = {
    "vcpu": 0.04048,
    "memory": 0.004445,
}

def get_ecs_rates(region_code: str) -> tuple:
    """Fetch ECS Fargate pricing rates. Returns ((vcpu_rate, mem_rate), source)."""
    vcpu_cached = get_cached_price("ecs", "vcpu_hour", region_code)
    mem_cached = get_cached_price("ecs", "mem_gb_hour", region_code)
    if vcpu_cached is not None and mem_cached is not None:
        return (vcpu_cached, mem_cached), "cache"

    region_name = get_region_name(region_code)
    try:
        vcpu_filters = [
            {"Type": "TERM_MATCH", "Field": "location", "Value": region_name},
            {"Type": "TERM_MATCH", "Field": "usageType", "Value": "Fargate-vCPU-Hours:perCPU"}
        ]
        vcpu_rate = get_aws_price("AmazonECS", vcpu_filters)

        mem_filters = [
            {"Type": "TERM_MATCH", "Field": "location", "Value": region_name},
            {"Type": "TERM_MATCH", "Field": "usageType", "Value": "Fargate-GB-Hours"}
        ]
        mem_rate = get_aws_price("AmazonECS", mem_filters)

        if vcpu_rate is not None and mem_rate is not None:
            set_cached_price("ecs", "vcpu_hour", region_code, vcpu_rate)
            set_cached_price("ecs", "mem_gb_hour", region_code, mem_rate)
            return (vcpu_rate, mem_rate), "aws-pricing-api"
    except Exception as e:
        print(f"⚠️ ECS pricing fetch failed: {e}")

    return (ECS_FALLBACKS["vcpu"], ECS_FALLBACKS["memory"]), "local-fallback"

def calculate_ecs_cost(body: dict) -> dict:
    """Calculate ECS Fargate runrate cost."""
    vcpus = float(body.get("vcpus", 2))
    memory_gb = float(body.get("memoryGB", 4))
    hours = float(body.get("usage", 720))
    region = body.get("region", "ap-south-1")

    (vcpu_rate, mem_rate), source = get_ecs_rates(region)

    vcpu_cost = vcpus * vcpu_rate * hours
    mem_cost = memory_gb * mem_rate * hours
    total_cost = vcpu_cost + mem_cost

    return {
        "service": "ecs",
        "resource": f"fargate-{vcpus}vCPU-{memory_gb}GB",
        "region": region,
        "cost_breakdown": {
            "vcpu_cost": round(vcpu_cost, 4),
            "memory_cost": round(mem_cost, 4),
            "calculated_cost": round(total_cost, 4)
        },
        "total_cost": round(total_cost, 4),
        "estimated_cost": round(total_cost, 4),
        "currency": "USD",
        "source": source
    }
