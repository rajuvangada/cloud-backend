import json
import os
import sys

# Reconfigure stdout/stderr encoding to UTF-8 to prevent charmap/CP1252 exceptions on Windows environments.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

# Ensure backend directory is in python search path for lambda execution imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from routes.cost_routes import route_request
from utils.response import serialize_response

# Print startup information
print("🔥 DEPLOYED VERSION: CLOUDINSIGHT-V2")

def lambda_handler(event, context):
    """
    AWS Lambda entry point routing handler.
    Extracts HTTP variables, applies CORS policies, and delegates to routes.
    """
    # 1. Define CORS headers
    cors_headers = {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Headers": "*",
        "Access-Control-Allow-Methods": "DELETE,GET,HEAD,OPTIONS,PATCH,POST,PUT"
    }

    # Log incoming event details
    print("🔥 EVENT RECEIVED:", event)

    # 2. Extract Route Path and HTTP Method supporting multiple formats
    path = event.get("rawPath", "") or event.get("path", "")
    method = event.get("httpMethod", "") or event.get("requestContext", {}).get("http", {}).get("method", "")

    print("🔥 PATH:", path)
    print("🔥 METHOD:", method)

    # 3. Intercept preflight OPTIONS request
    if method.upper() == "OPTIONS":
        return {
            "statusCode": 200,
            "headers": cors_headers,
            "body": json.dumps({"message": "CORS preflight validated"})
        }

    if not path:
        return {
            "statusCode": 400,
            "headers": cors_headers,
            "body": json.dumps({
                "error": True,
                "message": "Missing request resource path."
            })
        }

    # 4. Parse JSON Body safely
    body_str = event.get("body", "{}") or "{}"
    try:
        body = json.loads(body_str) if body_str else {}
    except Exception as e:
        print("🔥 ERROR:", e)
        return {
            "statusCode": 400,
            "headers": cors_headers,
            "body": json.dumps({
                "error": True,
                "message": f"Malformed request body payload: {e}"
            })
        }

    # 5. Delegate to routing system
    try:
        response_payload = route_request(path, method, body)
        
        # Check if the routed controller returned a logical error
        status_code = 400 if response_payload.get("error") else 200
        
        # Safe BSON-to-JSON serialization (prevents datetime and ObjectId crashes)
        serialized_payload = serialize_response(response_payload)
        
        return {
            "statusCode": status_code,
            "headers": cors_headers,
            "body": json.dumps(serialized_payload)
        }
        
    except Exception as e:
        # Global Error boundary safety capture
        print("🔥 ERROR:", e)
        return {
            "statusCode": 500,
            "headers": cors_headers,
            "body": json.dumps({
                "error": True,
                "message": f"Internal server error: {e}"
            })
        }
