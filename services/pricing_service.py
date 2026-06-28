import boto3
import json

# AWS Billing/Pricing API endpoints must run inside us-east-1
try:
    pricing_client = boto3.client("pricing", region_name="us-east-1")
except Exception as e:
    print(f"[WARNING] Could not initialize AWS Pricing Client (off-grid / credentials missing): {e}")
    pricing_client = None

# Region mapper to map code identifiers to Billing location filters
REGION_MAP = {
    "ap-south-1": "Asia Pacific (Mumbai)",
    "us-east-1": "US East (N. Virginia)",
    "us-east-2": "US East (Ohio)",
    "us-west-1": "US West (N. California)",
    "us-west-2": "US West (Oregon)",
    "eu-west-1": "EU (Ireland)",
    "eu-central-1": "EU (Frankfurt)",
    "ap-southeast-1": "Asia Pacific (Singapore)",
    "ap-southeast-2": "Asia Pacific (Sydney)",
    "ap-northeast-1": "Asia Pacific (Tokyo)",
}

def get_region_name(region_code: str) -> str:
    """Translate standard AWS region codes (ap-south-1) to Pricing location values."""
    return REGION_MAP.get(region_code, "Asia Pacific (Mumbai)")

def get_aws_price(service_code: str, filters: list) -> float:
    """
    Fetch on-demand pricing rates directly from AWS Pricing lookup API.
    Returns float price per unit or None if not found or API fails.
    """
    if not pricing_client:
        return None

    try:
        response = pricing_client.get_products(
            ServiceCode=service_code,
            Filters=filters
        )
        
        price_list = response.get("PriceList", [])
        if not price_list:
            return None

        # Parse stringified BSON-JSON product details
        product_data = json.loads(price_list[0])
        terms = product_data.get("terms", {})
        on_demand = terms.get("OnDemand", {})
        
        if not on_demand:
            return None
            
        first_term = list(on_demand.values())[0]
        price_dimensions = first_term.get("priceDimensions", {})
        
        if not price_dimensions:
            return None
            
        first_dimension = list(price_dimensions.values())[0]
        price_per_unit = float(first_dimension.get("pricePerUnit", {}).get("USD", 0))
        
        return price_per_unit

    except Exception as e:
        print(f"[ERROR] AWS Pricing API error on {service_code}: {e}")
        return None
