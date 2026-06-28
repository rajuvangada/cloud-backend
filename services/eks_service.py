from services.pricing_service import get_aws_price, get_region_name
from cache.cache_service import get_cached_price, set_cached_price

EKS_FALLBACK = 0.1000

def get_eks_rate(region_code: str) -> tuple:
    """Fetch EKS cluster hourly rate. Returns (price, source)."""
    cached_price = get_cached_price("eks", "cluster_hour", region_code)
    if cached_price is not None:
        return cached_price, "cache"

    region_name = get_region_name(region_code)
    filters = [
        {"Type": "TERM_MATCH", "Field": "location", "Value": region_name},
        {"Type": "TERM_MATCH", "Field": "productFamily", "Value": "Compute"}
    ]

    price = get_aws_price("AmazonEKS", filters)
    if price is not None:
        set_cached_price("eks", "cluster_hour", region_code, price)
        return price, "aws-pricing-api"

    return EKS_FALLBACK, "local-fallback"

def calculate_eks_cost(body: dict) -> dict:
    """Calculate EKS cluster runtime cost."""
    clusters = float(body.get("clusters", 1))
    hours = float(body.get("usage", 720))
    region = body.get("region", "ap-south-1")

    rate, source = get_eks_rate(region)
    total_cost = clusters * rate * hours

    return {
        "service": "eks",
        "resource": "eks-cluster",
        "region": region,
        "cost_breakdown": {
            "rate_per_hour": rate,
            "running_hours": hours,
            "calculated_cost": round(total_cost, 4)
        },
        "total_cost": round(total_cost, 4),
        "estimated_cost": round(total_cost, 4),
        "currency": "USD",
        "source": source
    }
