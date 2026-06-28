from utils.mongo_client import users

def login_user(body: dict) -> dict:
    """Handle user login authentication."""
    email = body.get("email")
    password = body.get("password")  # Password verification can be added here

    if not email:
        return {"error": True, "message": "Missing required field: 'email'"}

    try:
        user = users.find_one({"email": email})
        if not user:
            return {"error": True, "message": "Invalid email or password credentials."}

        return {
            "success": True,
            "user": {
                "id": str(user["_id"]),
                "name": user.get("name", "User"),
                "email": user.get("email")
            },
            "token": "mock-jwt-token-key-12345"
        }
    except Exception as e:
        print(f"🔥 Login error: {e}")
        return {"error": True, "message": f"Database query error: {e}"}

def register_user(body: dict) -> dict:
    """Handle new user registration."""
    name = body.get("name")
    email = body.get("email")
    password = body.get("password")

    if not name or not email:
        return {"error": True, "message": "Missing required fields: 'name' or 'email'"}

    try:
        existing = users.find_one({"email": email})
        if existing:
            return {"error": True, "message": "Email is already in use."}

        res = users.insert_one({"name": name, "email": email})
        return {
            "success": True,
            "user": {
                "id": str(res.inserted_id),
                "name": name,
                "email": email
            },
            "token": "mock-jwt-token-key-12345"
        }
    except Exception as e:
        print(f"🔥 Registration error: {e}")
        return {"error": True, "message": f"Database write error: {e}"}

def create_test_user(body: dict) -> dict:
    """Create a new test user in database (compatible with test-user endpoint)."""
    name = body.get("name", "Raju")
    email = body.get("email", "user4466@gmail.com")

    try:
        existing = users.find_one({"email": email})
        if existing:
            return {
                "message": "User already exists",
                "user": {
                    "id": str(existing["_id"]),
                    "name": existing.get("name"),
                    "email": existing.get("email")
                }
            }
        
        res = users.insert_one({"name": name, "email": email})
        return {
            "message": "User created successfully",
            "user": {
                "id": str(res.inserted_id),
                "name": name,
                "email": email
            }
        }
    except Exception as e:
        print(f"🔥 Test user creation error: {e}")
        return {"error": True, "message": f"Database write error: {e}"}

def get_profile(body: dict) -> dict:
    """Fetch user profile details (mocked session representation)."""
    try:
        user = users.find_one()
        if user:
            return {
                "user": {
                    "id": str(user["_id"]),
                    "name": user.get("name", "User"),
                    "email": user.get("email")
                }
            }
        return {
            "user": {
                "id": "usr-fallback",
                "name": "Fallback User",
                "email": "user4466@gmail.com"
            }
        }
    except Exception as e:
        print(f"🔥 Profile query error: {e}")
        return {"error": True, "message": f"Database query error: {e}"}
