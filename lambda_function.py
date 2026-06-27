import json
from pymongo import MongoClient
import os
from bson.json_util import dumps

# MongoDB Connection
client = MongoClient(os.environ["MONGODB_URI"])
db = client["cloudinsight"]

users = db["users"]
cost_history = db["cost_history"]
log_history = db["log_history"]

try:
    client.admin.command("ping")
    print("✅ MongoDB Connected")
except Exception as e:
    print("❌ MongoDB Connection Failed:", e)


def cost_estimator(body):
    hours = int(body.get("hours", 0))
    instance_type = body.get("instanceType", "t2.micro")

    prices = {
        "t2.micro": 0.0116,
        "t2.small": 0.023,
        "t3.micro": 0.0104
    }

    cost = hours * prices.get(instance_type, 0.0116)

    cost_history.insert_one({
        "hours": hours,
        "instance_type": instance_type,
        "estimated_cost": round(cost, 2)
    })

    return {
        "service": "Cost Estimator",
        "estimated_cost": round(cost, 2)
    }


def log_analyzer(body):
    log = body.get("log", "").lower()

    if "503" in log:
        result = "Service Unavailable. Check backend application."
    elif "timeout" in log:
        result = "Timeout issue. Check network or database."
    elif "connection refused" in log:
        result = "Service is not listening on the port."
    else:
        result = "Unknown issue."

    log_history.insert_one({
        "log": log,
        "analysis": result
    })

    return {
        "service": "Log Analyzer",
        "analysis": result
    }


def lambda_handler(event, context):
    path = event.get("rawPath", "")
    body = json.loads(event.get("body", "{}"))

    if path.endswith("/cost"):
        response = cost_estimator(body)

    elif path.endswith("/logs"):
        response = log_analyzer(body)
    
    elif path.endswith("/cost-history"):
        data = list(cost_history.find().sort("_id", -1).limit(20))
        response = json.loads(dumps(data))

    elif path.endswith("/log-history"):
        data = list(log_history.find().sort("_id", -1).limit(20))
        response = json.loads(dumps(data))
    elif path.endswith("/test-user"):
        users.insert_one({
            "name": "Raju",
            "email": "user4466@gmail.com"
        })

        response = {
            "message": "User created"
        }

    else:
        response = {
            "message": "Invalid endpoint"
        }

    return {
        "statusCode": 200,
        "body": json.dumps(response)
    }