import re
from datetime import datetime, timedelta, timezone

CATEGORY_KEYWORDS = {
    "Billing": ["refund", "payment", "charged", "invoice", "billing", "subscription"],
    "Technical": ["error", "bug", "crash", "not working", "login", "failed", "technical"],
    "Delivery": ["delivery", "shipment", "tracking", "package", "courier", "late"],
    "Account": ["account", "password", "profile", "verification", "locked"],
}
TEAM_MAP = {"Billing": "Finance Support", "Technical": "Technical Support",
            "Delivery": "Logistics Support", "Account": "Account Support",
            "General": "Customer Support"}

URGENT_TERMS = ["urgent", "immediately", "cannot access", "fraud", "security", "lost money", "business stopped"]
NEGATIVE_TERMS = ["angry", "terrible", "unacceptable", "disappointed", "frustrated", "worst", "never"]

def classify_ticket(subject: str, description: str):
    text = f"{subject} {description}".lower()
    scores = {category: sum(1 for word in words if word in text) for category, words in CATEGORY_KEYWORDS.items()}
    category = max(scores, key=scores.get) if max(scores.values(), default=0) else "General"
    negative = sum(1 for word in NEGATIVE_TERMS if word in text)
    sentiment = "Negative" if negative else ("Positive" if any(x in text for x in ["thank you", "great", "excellent"]) else "Neutral")
    urgent = any(term in text for term in URGENT_TERMS)
    priority = "High" if urgent or (sentiment == "Negative" and category in ["Billing", "Technical"]) else "Medium" if category != "General" else "Low"
    return {"category": category, "sentiment": sentiment, "priority": priority,
            "assigned_team": TEAM_MAP[category]}

def sla_deadline(priority: str):
    hours = {"High": 4, "Medium": 24, "Low": 72}.get(priority, 24)
    return (datetime.now(timezone.utc) + timedelta(hours=hours)).isoformat()

def clean_text(value: str, field: str):
    value = re.sub(r"\s+", " ", value or "").strip()
    if not value:
        raise ValueError(f"{field} cannot be empty")
    return value
