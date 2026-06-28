from datetime import datetime
from utils.mongo_client import log_history

def analyze_log_content(body: dict) -> dict:
    """
    Scan application debug streams, check code exceptions, port blockages, and 
    get remediation advice using structured rules.
    """
    log = body.get("log", "")
    log_lower = log.lower()
    
    if not log:
        return {
            "error": True,
            "message": "Missing required field: 'log'"
        }

    # Order of diagnostic priority: Throttling -> Out of Memory -> Database -> Security -> Network -> Timeouts -> Critical -> Error -> Warning -> Info
    if any(k in log_lower for k in ["throttle", "rate limit", "throttled"]):
        severity = "HIGH"
        category = "Performance"
        issue = "API Rate Limiting & Throttling"
        causes = [
            "Too many requests sent in a short window.", 
            "Provisioned concurrency limits reached on target APIs."
        ]
        actions = [
            "Implement exponential backoff retry policies.", 
            "Request quota increases or upgrade scaling concurrency configs."
        ]
    elif any(k in log_lower for k in ["out of memory", "oom", "heap memory", "malloc"]):
        severity = "CRITICAL"
        category = "Infrastructure"
        issue = "Out of Memory Exception"
        causes = [
            "Memory leaks in system threads.", 
            "Heavy processing exceeds runtime environment resources."
        ]
        actions = [
            "Increase serverless RAM parameters or host compute sizes.", 
            "Profile memory allocations and optimize garbage collection."
        ]
    elif any(k in log_lower for k in ["database", "postgres", "mysql", "mongodb", "connection pool", "sql"]):
        severity = "HIGH"
        category = "Database"
        issue = "Database Service Failure"
        causes = [
            "Connection pool socket limit exhausted.", 
            "Database credentials mismatch or server shutdown."
        ]
        actions = [
            "Verify database instance status and connectivity permissions.", 
            "Review database connection pool sizes or restart services."
        ]
    elif any(k in log_lower for k in ["auth", "login", "unauthorized", "credentials", "token", "sign-in"]):
        severity = "HIGH"
        category = "Security"
        issue = "Authentication Failure"
        causes = [
            "Expired login tokens or invalid credentials.", 
            "Missing required validation headers."
        ]
        actions = [
            "Provide fresh API credentials or token payloads.", 
            "Review identity provider configs and encryption signatures."
        ]
    elif any(k in log_lower for k in ["access denied", "forbidden", "permission denied", "iam policy"]):
        severity = "HIGH"
        category = "Security"
        issue = "Access Denied"
        causes = [
            "IAM policies or security keys do not authorize this action.", 
            "IP addresses blacklisted by firewalls."
        ]
        actions = [
            "Update security authorization policies.", 
            "Verify IAM roles or access rights assigned to resource clients."
        ]
    elif any(k in log_lower for k in ["network", "socket", "dns", "refused", "port"]):
        severity = "HIGH"
        category = "Network"
        issue = "Network Socket Connection Failure"
        causes = [
            "Services not listening on target ports.", 
            "Downstream firewalls blocking inbound transit routes."
        ]
        actions = [
            "Confirm port binds or listening status using netstat.", 
            "Update routing tables and security groups ingress policies."
        ]
    elif any(k in log_lower for k in ["timeout", "gateway timeout", "expired"]):
        severity = "HIGH"
        category = "Performance"
        issue = "Connection Timeout"
        causes = [
            "Unoptimized queries blocking execution loops.", 
            "Network response latency exceeded HTTP request limits."
        ]
        actions = [
            "Add index search options to databases.", 
            "Verify connection keep-alive headers and routing rules."
        ]
    elif any(k in log_lower for k in ["critical", "fatal", "panic"]):
        severity = "CRITICAL"
        category = "Infrastructure"
        issue = "Critical System Failure"
        causes = [
            "Core process terminated unexpectedly.", 
            "Syntax exceptions or compiler panic events."
        ]
        actions = [
            "Check kernel system logs for details.", 
            "Deploy hotfix code adjustments after code reviews."
        ]
    elif any(k in log_lower for k in ["error", "exception", "crash"]):
        severity = "HIGH"
        category = "Deployment"
        issue = "Runtime Application Error"
        causes = [
            "Unhandled runtime exceptions.", 
            "Unmatched variable properties inside application logic."
        ]
        actions = [
            "Check exceptions backtrace lines for reference.", 
            "Verify input parameters conform to interface types."
        ]
    elif any(k in log_lower for k in ["warn", "warning"]):
        severity = "MEDIUM"
        category = "AWS Service Issues"
        issue = "Diagnostic Warning Alert"
        causes = [
            "Non-critical threshold exceedances.", 
            "Deprecated function versions called in runtime scripts."
        ]
        actions = [
            "Review deprecation timelines and migrate functions.", 
            "Configure system parameters to prevent warning conditions."
        ]
    else:
        severity = "INFO"
        category = "Deployment"
        issue = "Information Stream Logs"
        causes = [
            "Standard info logger lines.", 
            "Normal application events trace flow logs."
        ]
        actions = [
            "No diagnostic remediation actions required."
        ]

    # Combine analysis text for backwards compatibility
    analysis_text = f"{issue}. {causes[0] if causes else ''}"

    result_payload = {
        "severity": severity,
        "category": category,
        "issue": issue,
        "possible_causes": causes,
        "recommended_actions": actions,
        # Keep backward compatibility properties so older client code doesn't break
        "service": "Log Analyzer",
        "analysis": analysis_text
    }

    try:
        # Save analysis report inside log_history collection
        log_history.insert_one({
            "log": log,
            "severity": severity,
            "category": category,
            "issue": issue,
            "possible_causes": causes,
            "recommended_actions": actions,
            "analysis": analysis_text,
            "timestamp": datetime.utcnow()
        })
    except Exception as e:
        print(f"⚠️ Failed to write log analysis to MongoDB: {e}")

    return result_payload
