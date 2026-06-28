from datetime import datetime, timedelta
from utils.mongo_client import cached_pricing

CACHE_EXPIRY_HOURS = 24

def get_cached_price(service: str, resource: str, region: str) -> float:
    """
    Search pricing cache. Returns float price if found and fresh, else None.
    Supports both datetime and ISO string timestamp formats.
    """
    try:
        record = cached_pricing.find_one({
            "service": service,
            "resource": resource,
            "region": region
        })
        
        if not record:
            return None

        # Check if record has expired
        timestamp_value = record.get("timestamp")
        if not timestamp_value:
            return None

        if isinstance(timestamp_value, str):
            # Convert ISO string format. Replace Z with +00:00 for python fromisoformat compatibility.
            ts_str = timestamp_value.replace("Z", "+00:00")
            timestamp = datetime.fromisoformat(ts_str)
            # Make naive if needed
            if timestamp.tzinfo is not None:
                timestamp = timestamp.replace(tzinfo=None)
        else:
            timestamp = timestamp_value

        if datetime.utcnow() - timestamp > timedelta(hours=CACHE_EXPIRY_HOURS):
            return None

        return float(record.get("price", 0.0))
    except Exception as e:
        print(f"🔥 Cache read error: {e}")
        return None

def set_cached_price(service: str, resource: str, region: str, price: float) -> bool:
    """
    Insert or update a pricing cache record with a fresh timestamp.
    """
    try:
        cached_pricing.update_one(
            {
                "service": service,
                "resource": resource,
                "region": region
            },
            {
                "$set": {
                    "price": price,
                    "timestamp": datetime.utcnow()
                }
            },
            upsert=True
        )
        return True
    except Exception as e:
        print(f"🔥 Cache write error: {e}")
        return False
