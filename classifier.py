"""
Module: classifier.py
Purpose: Classifies emails into categories (e.g., work, personal, spam).
Phase: C
"""

# inboxpilot/classifier.py

"""
Phase C — Rule-based starter classifier for InboxPilot.
Updated to include a simple `predict_category(email_text)` function for UI Phase E.
"""

from typing import Dict, Optional, Set
import re

# Categories we will use. You can change or extend these later.
CATEGORIES = [
    "Urgent",
    "Work",
    "Personal",
    "Newsletter",
    "Promotion",
    "Spam",
    "General",
]

# Priority order used when multiple categories match. Higher index = lower priority.
PRIORITY = {
    "Urgent": 0,
    "Spam": 1,
    "Personal": 2,
    "Work": 3,
    "Newsletter": 4,
    "Promotion": 5,
    "General": 6,
}

URL_RE = re.compile(r"https?://")


def _safe_lower(text: Optional[str]) -> str:
    return (text or "").lower()


def classify_email(email: Dict[str, str], contacts: Optional[Set[str]] = None, debug: bool = False) -> Dict:
    """
    Full rule-based classifier.
    email: dict with keys: subject, from_email, from_name, body
    Returns dict with category, confidence, rules_triggered, candidate_scores
    """
    contacts = contacts or set()

    subject = _safe_lower(email.get("subject"))
    body = _safe_lower(email.get("body"))
    from_email = _safe_lower(email.get("from_email"))
    from_name = _safe_lower(email.get("from_name"))

    rules_triggered = []
    scores = {c: 0.0 for c in CATEGORIES}

    # Heuristic rules
    if any(w in subject for w in ["urgent", "asap", "immediately", "action required", "response needed"]):
        rules_triggered.append("contains_urgent_word")
        scores["Urgent"] += 0.9

    if "unsubscribe" in subject or "unsubscribe" in body or "newsletter" in subject:
        rules_triggered.append("contains_unsubscribe_or_newsletter")
        scores["Newsletter"] += 0.9

    if any(w in subject for w in ["promo", "sale", "discount", "offer", "deal", "coupon"]) or any(w in body for w in ["limited time", "buy now", "shop now"]):
        rules_triggered.append("contains_promo_words")
        scores["Promotion"] += 0.8

    if any(w in subject for w in ["invoice", "receipt", "payment", "bill", "invoice #", "statement"]) or any(w in body for w in ["attached invoice", "please find attached"]):
        rules_triggered.append("contains_invoice_or_payment")
        scores["Work"] += 0.8

    if any(w in subject for w in ["meeting", "schedule", "agenda", "minutes", "follow up"]) or any(w in body for w in ["please review", "please see", "let me know your availability"]):
        rules_triggered.append("contains_meeting_words")
        scores["Work"] += 0.6

    if any(w in subject for w in ["application", "resume", "cv", "interview"]) or any(w in body for w in ["position", "role", "apply for"]):
        rules_triggered.append("contains_job_words")
        scores["Work"] += 0.65

    if from_email in contacts or from_name in contacts:
        rules_triggered.append("sender_in_contacts")
        scores["Personal"] += 0.9

    if any(x in from_email for x in ["noreply@", "no-reply", "no_reply", "donotreply", "donotreply@"]):
        rules_triggered.append("no_reply_sender")
        scores["Newsletter"] += 0.5
        scores["Promotion"] += 0.3

    link_count = len(URL_RE.findall(body))
    if link_count >= 4 or any(w in subject for w in ["congratulations", "you won", "winner", "free", "claim now"]):
        rules_triggered.append("spam_like_features")
        scores["Spam"] += 0.75

    if any(w in subject for w in ["delivered", "shipment", "tracking", "shipped", "out for delivery"]) or any(w in body for w in ["tracking number"]):
        rules_triggered.append("contains_shipment_words")
        scores["General"] += 0.6
        scores["Work"] += 0.2

    scores["General"] += 0.05

    total_score = sum(scores.values())
    if total_score <= 0:
        chosen = "General"
        confidence = 0.5
    else:
        candidates = sorted(scores.items(), key=lambda x: (-x[1], PRIORITY.get(x[0], 99)))
        chosen, chosen_score = candidates[0]
        frac = chosen_score / (total_score + 1e-9)
        confidence = 0.5 + 0.48 * frac

    return {
        "category": chosen,
        "confidence": round(float(confidence), 2),
        "rules_triggered": rules_triggered,
        "candidate_scores": {k: round(v, 3) for k, v in scores.items()},
    }


# -------------------
# New simple wrapper for Phase E UI
def predict_category(email_text: str) -> str:
    """
    Minimal function for UI tab.
    Uses simple keyword rules to classify text.
    """
    # Wrap the text into the dict format expected by classify_email
    email_dict = {"subject": email_text, "from_email": "", "from_name": "", "body": email_text}
    result = classify_email(email_dict)
    return result["category"]


# -------------------
# Optional: CLI test harness
if __name__ == "__main__":
    examples = [
        "Your invoice for August is attached.",
        "Big SALE — 50% off, limited time!",
        "Can we meet tomorrow?",
        "You won a prize! Claim now",
        "Weekly newsletter — highlights",
    ]

    for ex in examples:
        cat = predict_category(ex)
        print(f"Text: {ex}\nPredicted category: {cat}\n{'-'*40}")
