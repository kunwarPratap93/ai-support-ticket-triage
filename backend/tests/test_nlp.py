import pytest
from app.analyzer.nlp import analyze_ticket

def test_billing_classification():
    res = analyze_ticket("I need a refund for my last invoice.")
    assert res["category"] == "Billing"
    assert "refund" in res["keywords"]
    assert "invoice" in res["keywords"]
    assert res["confidence_score"] > 0.5

def test_urgency_detection():
    res = analyze_ticket("The application is down and we need it back asap!")
    assert "down" in res["urgency_signals"]
    assert "asap" in res["urgency_signals"]
    # Usually this is priority P1 or higher
    assert res["priority"] in ["P0", "P1"]

def test_priority_assignment_feature_request():
    res = analyze_ticket("It would be a great feature to add dark mode.")
    assert res["category"] == "Feature Request"
    assert res["priority"] == "P3"
    
def test_custom_twist_security_p0():
    res = analyze_ticket("My account was hacked and there is a security vulnerability.")
    assert "hack" in res["keywords"] or "security" in res["keywords"]
    assert res["priority"] == "P0"
    assert res["confidence_score"] > 0.9

def test_empty_string_behavior():
    res = analyze_ticket("   ")
    assert res["category"] == "Other"
    assert res["confidence_score"] == 0.2

def test_account_category():
    res = analyze_ticket("I can't reset my password to sign in.")
    assert res["category"] == "Account"
    assert res["priority"] == "P2"
    assert "password" in res["keywords"]

def test_technical_category_p1():
    res = analyze_ticket("There is a bug in the system menu.")
    assert res["category"] == "Technical"
    assert res["priority"] == "P1"  # Technical defaults to P1 without urgency

def test_maximum_confidence_cap():
    # Adding lots of matches to ensure it caps at 0.95 and not overflow
    text = "urgent asap error bug crash immediately down broken"
    res = analyze_ticket(text)
    assert res["confidence_score"] == 0.95
