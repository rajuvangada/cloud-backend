import os
import json

# 1. Load local environment variables from backend/.env
if os.path.exists(".env"):
    with open(".env") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                os.environ[key] = val.strip().strip('"').strip("'")

# Set standard database fallback values if not populated
if "MONGODB_URI" not in os.environ:
    os.environ["MONGODB_URI"] = "mongodb://localhost:27017/cloudinsight"

# Import lambda_handler
from lambda_function import lambda_handler

def print_test_case(name, event):
    print(f"\n--- Running Test: {name} ---")
    response = lambda_handler(event, None)
    print(f"Status Code: {response['statusCode']}")
    print(f"Headers: {json.dumps(response['headers'], indent=2)}")
    print(f"Body: {json.dumps(json.loads(response['body']), indent=2)}")

if __name__ == "__main__":
    print("Starting Backend Integration Test Suite...")

    # Test Case 1: OPTIONS Preflight Check
    preflight_event = {
        "httpMethod": "OPTIONS",
        "path": "/cost"
    }
    print_test_case("OPTIONS preflight", preflight_event)

    # Test Case 2: EC2 cost calculation
    ec2_event = {
        "httpMethod": "POST",
        "path": "/cost",
        "body": json.dumps({
            "service": "ec2",
            "resource": "t3.micro",
            "usage": 720,
            "region": "ap-south-1"
        })
    }
    print_test_case("EC2 Cost Calculation (t3.micro, ap-south-1, 720h)", ec2_event)

    # Test Case 3: S3 storage cost calculation
    s3_event = {
        "httpMethod": "POST",
        "path": "/cost",
        "body": json.dumps({
            "service": "s3",
            "usage": 250, # 250 GB standard storage
            "region": "us-east-1"
        })
    }
    print_test_case("S3 Cost Calculation (250GB, us-east-1)", s3_event)

    # Test Case 4: Lambda compute calculation
    lambda_event = {
        "httpMethod": "POST",
        "path": "/cost",
        "body": json.dumps({
            "service": "lambda",
            "usage": 5000000, # 5 Million requests
            "duration_ms": 250, # 250ms avg run duration
            "memory_mb": 1024, # 1GB RAM configuration
            "region": "us-west-2"
        })
    }
    print_test_case("AWS Lambda Compute Calculation", lambda_event)

    # Test Case 5: RDS instance calculation (using new nested usage parameter format)
    rds_event = {
        "httpMethod": "POST",
        "path": "/cost",
        "body": json.dumps({
            "service": "rds",
            "region": "ap-south-1",
            "database_engine": "PostgreSQL",
            "usage": {
                "instanceType": "db.t3.small",
                "hours": 168
            }
        })
    }
    print_test_case("RDS Compute Instance Calculation (New Format)", rds_event)

    # Test Case 6: DynamoDB capability calculation
    dynamodb_event = {
        "httpMethod": "POST",
        "path": "/cost",
        "body": json.dumps({
            "service": "dynamodb",
            "wcu": 10,
            "rcu": 15,
            "storageGB": 50,
            "usage": 720,
            "region": "ap-south-1"
        })
    }
    print_test_case("DynamoDB Cost Calculation", dynamodb_event)

    # Test Case 6.1: EKS cost calculation (Tier 1)
    eks_event = {
        "httpMethod": "POST",
        "path": "/cost",
        "body": json.dumps({
            "service": "eks",
            "clusters": 2,
            "usage": 720,
            "region": "us-east-1"
        })
    }
    print_test_case("EKS Cost Calculation (Tier 1)", eks_event)

    # Test Case 6.2: CloudWatch logs calculation (Tier 2)
    cw_event = {
        "httpMethod": "POST",
        "path": "/cost",
        "body": json.dumps({
            "service": "cloudwatch",
            "usage": 500, # 500 GB logs ingested
            "region": "ap-south-1"
        })
    }
    print_test_case("CloudWatch Cost Calculation (Tier 2)", cw_event)

    # Test Case 6.3: SageMaker (Tier 3 unsupported)
    sagemaker_event = {
        "httpMethod": "POST",
        "path": "/cost",
        "body": json.dumps({
            "service": "sagemaker",
            "usage": {
                "resource": "ml.t3.medium",
                "usage": 100
            }
        })
    }
    print_test_case("SageMaker Unsupported Calculation (Tier 3)", sagemaker_event)

    # Test Case 6.4: Get Services Catalog
    services_event = {
        "httpMethod": "GET",
        "path": "/services",
    }
    print_test_case("GET /services catalog", services_event)

    # Test Case 6.5: POST /logs analyzer
    logs_event = {
        "httpMethod": "POST",
        "path": "/logs",
        "body": json.dumps({
            "log": "2026-06-27T14:02:11.204Z [ERROR] connection refused: DB connection failed on port 5432 after retry limit. Pool exhausted."
        })
    }
    print_test_case("POST /logs diagnostic scanner", logs_event)

    # Test Case 7: Invalid Route Match
    invalid_event = {
        "httpMethod": "POST",
        "path": "/invalid-route",
        "body": "{}"
    }
    print_test_case("Invalid Route check", invalid_event)
