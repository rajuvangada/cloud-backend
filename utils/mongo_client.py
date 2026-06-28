import os
from pymongo import MongoClient

# Fetch connection URI from environment
MONGO_URI = os.environ.get("MONGODB_URI")
DB_NAME = os.environ.get("DATABASE_NAME", "cloudinsight")

if not MONGO_URI:
    raise ValueError("MONGODB_URI environment variable is missing!")

# Client initialization
client = MongoClient(MONGO_URI)
db = client[DB_NAME]

# Collections export
users = db["users"]
cost_history = db["cost_history"]
log_history = db["log_history"]
cached_pricing = db["cached_pricing"]
service_usage_logs = db["service_usage_logs"]

# Connection verification ping
try:
    client.admin.command("ping")
    print("[OK] MongoDB Atlas Connection Verified successfully")
except Exception as e:
    print(f"[FAIL] MongoDB Connection Failed: {e}")
