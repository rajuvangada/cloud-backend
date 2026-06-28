def calculate_ses_cost(body: dict) -> dict:
    """Calculate SES email sending costs."""
    emails_sent = float(body.get("usage", 1000.0))
    region = body.get("region", "ap-south-1")
    rate_per_thousand = 0.1000 # $0.10 per 1000 emails

    total_cost = (emails_sent / 1000.0) * rate_per_thousand

    return {
        "service": "ses",
        "resource": "outbound-emails",
        "region": region,
        "cost_breakdown": {
            "emails_sent": emails_sent,
            "rate_per_thousand": rate_per_thousand,
            "calculated_cost": round(total_cost, 4)
        },
        "total_cost": round(total_cost, 4),
        "estimated_cost": round(total_cost, 4),
        "currency": "USD",
        "source": "formula-calculator"
    }
