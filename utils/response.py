import datetime
from bson import ObjectId

def serialize_response(payload):
    """
    Recursively normalize any dict/list containing datetime and ObjectId types
    to plain strings so they don't produce BSON objects in the final JSON response.
    """
    if payload is None:
        return None
    if isinstance(payload, dict):
        new_dict = {}
        for k, v in payload.items():
            if k == "_id" and (isinstance(v, ObjectId) or type(v).__name__ == 'ObjectId'):
                new_dict[k] = str(v)
            elif isinstance(v, datetime.datetime):
                new_dict[k] = v.isoformat() + "Z"
            else:
                new_dict[k] = serialize_response(v)
        return new_dict
    elif isinstance(payload, list):
        return [serialize_response(x) for x in payload]
    elif isinstance(payload, ObjectId) or type(payload).__name__ == 'ObjectId':
        return str(payload)
    elif isinstance(payload, datetime.datetime):
        return payload.isoformat() + "Z"
    else:
        return payload
