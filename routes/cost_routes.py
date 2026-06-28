import json
from controllers.cost_controller import calculate_service_cost
from controllers.log_controller import analyze_log_content
from controllers.auth_controller import login_user, register_user, create_test_user, get_profile
from utils.mongo_client import cost_history, log_history

def route_request(path: str, method: str, body: dict) -> dict:
    """
    Route API requests to their respective controllers.
    Ensures both /login and /auth/login route to the auth controller.
    """
    path_suffix = path.strip().lower()
    method_upper = method.upper()

    # 1. Cost Calculations Router
    if path_suffix.endswith("/cost") and method_upper == "POST":
        return calculate_service_cost(body)

    # 2. Log Analysis Router
    elif path_suffix.endswith("/logs") and method_upper == "POST":
        return analyze_log_content(body)

    # 3. Cost History Router
    elif path_suffix.endswith("/cost-history") and method_upper == "GET":
        try:
            records = list(cost_history.find().sort("_id", -1).limit(20))
            return {"data": records}
        except Exception as e:
            print("🔥 cost-history error:", str(e))
            return {"error": True, "message": f"Failed to fetch cost history: {e}"}

    # 4. Log History Router
    elif path_suffix.endswith("/log-history") and method_upper == "GET":
        try:
            records = list(log_history.find().sort("_id", -1).limit(20))
            return {"data": records}
        except Exception as e:
            print("🔥 log-history error:", str(e))
            return {"error": True, "message": f"Failed to fetch log history: {e}"}

    # 5. Auth Login Router
    elif path_suffix.endswith("/login") and method_upper == "POST":
        return login_user(body)

    # 6. Auth Registration Router
    elif path_suffix.endswith("/register") and method_upper == "POST":
        return register_user(body)

    # 7. Auth Profile Router
    elif path_suffix.endswith("/profile") and method_upper == "GET":
        return get_profile(body)

    # 8. Test User Seeding Router
    elif path_suffix.endswith("/test-user") and method_upper == "POST":
        return create_test_user(body)

    # 8.1 Fetch AWS Services Catalog Router
    elif path_suffix.endswith("/services") and method_upper == "GET":
        try:
            from catalog.aws_services import get_all_services
            return {"data": get_all_services()}
        except Exception as e:
            print("🔥 services catalog fetch error:", str(e))
            return {"error": True, "message": f"Failed to fetch service catalog: {e}"}

    # 9. Fallback 404 handler
    else:
        return {
            "error": True,
            "message": f"Invalid API endpoint path or method: '{method} {path}'"
        }