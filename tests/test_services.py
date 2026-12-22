from app.services import classify_ticket, clean_text

def test_urgent_technical_ticket_is_high_priority():
    result = classify_ticket("Login error", "Urgent: login is not working and I cannot access my account.")
    assert result["category"] == "Technical"
    assert result["priority"] == "High"
    assert result["assigned_team"] == "Technical Support"

def test_billing_ticket_is_classified():
    result = classify_ticket("Refund request", "I was charged twice for my subscription.")
    assert result["category"] == "Billing"

def test_general_ticket_defaults_to_low():
    result = classify_ticket("General question", "I would like to know about your office location.")
    assert result["category"] == "General"
    assert result["priority"] == "Low"

def test_clean_text_rejects_empty():
    try:
        clean_text("  ", "subject")
        assert False
    except ValueError:
        assert True
