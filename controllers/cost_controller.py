from datetime import datetime
from services.ec2_service import calculate_ec2_cost
from services.s3_service import calculate_s3_cost
from services.lambda_service import calculate_lambda_cost
from services.rds_service import calculate_rds_cost
from services.dynamodb_service import calculate_dynamodb_cost
from services.generic_service import calculate_generic_cost
from utils.mongo_client import cost_history, service_usage_logs
from catalog.aws_services import SERVICES_CATALOG

# Lookup map for fast tier checking
SERVICES_BY_ID = {s["id"]: s for s in SERVICES_CATALOG}

def calculate_service_cost(body: dict) -> dict:
    """
    Route cost requests to the correct service calculator,
    log executions in MongoDB history, and return standard response payload.
    """
    service = body.get("service", "ec2").lower()

    # Dynamic catalog check for Tier 3 (unsupported services) or unknown
    service_info = SERVICES_BY_ID.get(service)
    
    # Check if the service is unsupported tier (Tier 3)
    if service_info and service_info.get("tier") == 3:
        return {
            "supported": False,
            "message": "Pricing engine coming soon."
        }

    # Support nested "usage" parameters from the new service catalog schema
    usage_dict = body.get("usage")
    if isinstance(usage_dict, dict):
        params = {**body}
        for k, v in usage_dict.items():
            params[k] = v
        
        # Override key mappings to prevent passing dict types to service calculators
        if "hours" in usage_dict:
            params["usage"] = usage_dict["hours"]
        elif "storageGB" in usage_dict:
            params["usage"] = usage_dict["storageGB"]
        elif "requests" in usage_dict:
            params["usage"] = usage_dict["requests"]
        else:
            # Check standard name parameter configurations
            if "usage" in usage_dict:
                params["usage"] = usage_dict["usage"]
            elif "storage_gb" in usage_dict:
                params["usage"] = usage_dict["storage_gb"]
            else:
                del params["usage"]
            
        if "instanceType" in usage_dict:
            params["resource"] = usage_dict["instanceType"]
    else:
        params = body

    # Route mappings to specific service files
    if service == "ec2":
        result = calculate_ec2_cost(params)
    elif service == "s3":
        result = calculate_s3_cost(params)
    elif service == "lambda":
        result = calculate_lambda_cost(params)
    elif service == "rds":
        result = calculate_rds_cost(params)
    elif service == "dynamodb":
        result = calculate_dynamodb_cost(params)
    elif service == "ebs":
        from services.ebs_service import calculate_ebs_cost
        result = calculate_ebs_cost(params)
    elif service == "ecs":
        from services.ecs_service import calculate_ecs_cost
        result = calculate_ecs_cost(params)
    elif service == "eks":
        from services.eks_service import calculate_eks_cost
        result = calculate_eks_cost(params)
    elif service == "redshift":
        from services.redshift_service import calculate_redshift_cost
        result = calculate_redshift_cost(params)
    elif service == "opensearch":
        from services.opensearch_service import calculate_opensearch_cost
        result = calculate_opensearch_cost(params)
    elif service == "elasticache":
        from services.elasticache_service import calculate_elasticache_cost
        result = calculate_elasticache_cost(params)
    elif service == "documentdb":
        from services.documentdb_service import calculate_documentdb_cost
        result = calculate_documentdb_cost(params)
    elif service == "memorydb":
        from services.memorydb_service import calculate_memorydb_cost
        result = calculate_memorydb_cost(params)
    elif service == "fsx":
        from services.fsx_service import calculate_fsx_cost
        result = calculate_fsx_cost(params)
    elif service == "api-gateway":
        from services.apigateway_service import calculate_apigateway_cost
        result = calculate_apigateway_cost(params)
    elif service == "cloudfront":
        from services.cloudfront_service import calculate_cloudfront_cost
        result = calculate_cloudfront_cost(params)
    elif service == "route53":
        from services.route53_service import calculate_route53_cost
        result = calculate_route53_cost(params)
    elif service == "sns":
        from services.sns_service import calculate_sns_cost
        result = calculate_sns_cost(params)
    elif service == "sqs":
        from services.sqs_service import calculate_sqs_cost
        result = calculate_sqs_cost(params)
    elif service == "eventbridge":
        from services.eventbridge_service import calculate_eventbridge_cost
        result = calculate_eventbridge_cost(params)
    elif service == "ses":
        from services.ses_service import calculate_ses_cost
        result = calculate_ses_cost(params)
    elif service == "cloudwatch":
        from services.cloudwatch_service import calculate_cloudwatch_cost
        result = calculate_cloudwatch_cost(params)
    elif service == "aurora":
        params["database_engine"] = params.get("database_engine", "Aurora PostgreSQL")
        result = calculate_rds_cost(params)
        result["service"] = "aurora"
    elif service == "backup":
        from services.backup_service import calculate_backup_cost
        result = calculate_backup_cost(params)
    elif service == "datatransfer":
        from services.datatransfer_service import calculate_datatransfer_cost
        result = calculate_datatransfer_cost(params)
    else:
        result = calculate_generic_cost(params)

    # If the calculator returned an error key (e.g. invalid arguments)
    if not isinstance(result, dict) or result.get("error"):
        return result

    # Standardize output response format for full compatibility
    cost_val = result.get("total_cost", result.get("estimated_cost", 0.0))
    result["total_cost"] = cost_val
    result["estimated_cost"] = cost_val
    if "currency" not in result:
        result["currency"] = "USD"
    if "source" not in result:
        result["source"] = "local-fallback"

    try:
        # 1. Log to history collection (for frontend grids)
        cost_history.insert_one({
            "service": result["service"],
            "resource": result["resource"],
            "estimated_cost": result["estimated_cost"],
            "currency": result.get("currency", "USD"),
            "timestamp": datetime.utcnow(),
            "region": result.get("region", "ap-south-1"),
            "source": result.get("source", "local-fallback")
        })

        # 2. Log to full auditing logs (service_usage_logs)
        service_usage_logs.insert_one({
            "service": result["service"],
            "input": body,
            "output_cost": result["estimated_cost"],
            "timestamp": datetime.utcnow()
        })
    except Exception as e:
        print(f"⚠️ Failed to log audit records in MongoDB: {e}")

    return result
