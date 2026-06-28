from services.pricing_service import get_aws_price, get_region_name
from cache.cache_service import get_cached_price, set_cached_price

SERVICE_MAPPINGS = {
    "ec2": "AmazonEC2",
    "s3": "AmazonS3",
    "lambda": "AWSLambda",
    "rds": "AmazonRDS",
    "dynamodb": "AmazonDynamoDB",
    "cloudfront": "AmazonCloudFront",
    "api-gateway": "AmazonApiGateway",
    "athena": "AmazonAthena",
    "sagemaker": "AmazonSageMaker",
    "kms": "awskms",
    "route53": "AmazonRoute53",
    "vpc": "AmazonVPC",
    "secretsmanager": "AWSSecretsManager",
    "ecs": "AmazonECS",
    "eks": "AmazonEKS",
    "glue": "AWSGlue",
    "emr": "AmazonEMR",
    "cloudwatch": "AmazonCloudWatch",
    "cloudtrail": "AWSCloudTrail",
}

# Fallback generic unit rates for other services
FALLBACK_UNIT_RATES = {
    "cloudfront": 0.0850,
    "api-gateway": 0.0000035,
    "athena": 0.0050,
    "sagemaker": 0.0560,
    "kms": 0.0300,
    "route53": 0.4000,
    "secretsmanager": 0.4000,
    "cloudwatch": 0.3000,
    "ecs": 0.0400,
    "eks": 0.1000,
}

def get_generic_service_rate(service_name: str, resource: str, region_code: str) -> tuple:
    """Resolve rate details for standard or generic services. Returns (price, source)."""
    # 1. Read Cache
    cached_price = get_cached_price(service_name, resource, region_code)
    if cached_price is not None:
        return cached_price, "cache"

    # 2. Try AWS Pricing Lookup
    service_code = SERVICE_MAPPINGS.get(service_name)
    if service_code:
        region_name = get_region_name(region_code)
        filters = [
            {"Type": "TERM_MATCH", "Field": "location", "Value": region_name}
        ]
        
        # If a specific usage type is queryable
        if resource and resource != "standard-resource":
            filters.append({"Type": "TERM_MATCH", "Field": "usageType", "Value": resource})
            
        price = get_aws_price(service_code, filters)
        if price is not None:
            set_cached_price(service_name, resource, region_code, price)
            return price, "aws-pricing-api"

    # 3. Fallback
    fallback_rate = FALLBACK_UNIT_RATES.get(service_name, 0.0200)
    return fallback_rate, "local-fallback"

def calculate_generic_cost(body: dict) -> dict:
    """Calculate cost for any generic AWS service input."""
    service_name = body.get("service", "generic").lower()
    resource = body.get("resource", "standard-resource")
    usage_value = float(body.get("usage", 100)) # default 100 units
    region = body.get("region", "ap-south-1")
    unit = body.get("unit", "units")

    rate, source = get_generic_service_rate(service_name, resource, region)
    total_cost = rate * usage_value

    return {
        "service": service_name,
        "resource": resource,
        "region": region,
        "cost_breakdown": {
            "usage_amount": usage_value,
            "unit_type": unit,
            "unit_rate": rate,
            "calculated_cost": round(total_cost, 4)
        },
        "total_cost": round(total_cost, 4),
        "currency": "USD",
        "source": source
    }
