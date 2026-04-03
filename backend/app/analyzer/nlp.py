import json
import os
import re

RULES_FILE = os.path.join(os.path.dirname(__file__), "rules.json")

def load_rules():
    with open(RULES_FILE, "r") as f:
        return json.load(f)

rules = load_rules()

def clean_text(text: str) -> str:
    # Lowercase and remove punctuation (basic)
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s]', '', text)
    return text

def analyze_ticket(message: str):
    cleaned = clean_text(message)
    words = cleaned.split()
    
    found_keywords = set()
    category_scores = {cat: 0 for cat in rules["categories"].keys()}
    
    # 1. Classification (Keyword-Based)
    for category, kws in rules["categories"].items():
        for kw in kws:
            if kw in cleaned:
                # Weighted score: longer phrases might mean more, but we just add 1 per match
                category_scores[category] += 1
                found_keywords.add(kw)
    
    # Determine the highest scored category
    best_category = "Other"
    max_score = 0
    for cat, score in category_scores.items():
        if score > max_score:
            max_score = score
            best_category = cat

    # 2. Urgency Detection
    urgency_signals = []
    for ug in rules["urgency"]:
        if ug in cleaned:
            urgency_signals.append(ug)
            found_keywords.add(ug)

    # 3. Custom Twist: Security Keywords -> P0
    security_threat = False
    for sq in rules["security"]:
        if sq in cleaned:
            security_threat = True
            found_keywords.add(sq)
            urgency_signals.append(sq) # Add to signals as well

    # Calculate confidence score
    # Improved heuristics based on category strength and urgency signals
    category_matches = sum(category_scores.values())
    
    if category_matches == 0 and len(urgency_signals) == 0:
        confidence_score = 0.2 # Very low confidence if fallback 'Other' and no urgency
    else:
        # Base 0.5 + 0.15 per category match + 0.1 per urgency signal
        score = 0.5 + (category_matches * 0.15) + (len(urgency_signals) * 0.1)
        confidence_score = min(0.95, score)

    # Special adjustment for Custom Twist
    if security_threat:
        confidence_score = 0.99

    # 4. Priority Assignment
    # Scoring logic: Base priority
    is_critical_failure = best_category == "Technical" and len(urgency_signals) > 0
    has_urgency = len(urgency_signals) > 0

    priority = "P3"
    
    if security_threat:
        priority = "P0" # CUSTOM TWIST: Security issue always absolute highest priority
    elif is_critical_failure:
        priority = "P0"
    elif best_category == "Technical" or has_urgency:
        priority = "P1"
    elif best_category in ["Billing", "Account"]:
        priority = "P2"
    
    if best_category == "Feature Request":
        priority = "P3"
        
    return {
        "category": best_category,
        "priority": priority,
        "keywords": list(found_keywords),
        "urgency_signals": urgency_signals,
        "confidence_score": round(confidence_score, 2)
    }
