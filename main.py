import os
import argparse
from typing import Any, Dict

# --- Import SheetsLogger ---
from .sheets_logger import SheetsLogger

from .summarizer import Summarizer
from .reply_generator import ReplyGenerator

# --- Import webhook ---
from .workflows import trigger_webhook_with_retry

# --- Safe imports for Phase B/C modules ---
try:
    from .email_fetcher import fetch_latest_emails as fetch_last_n_emails
except Exception:
    def fetch_last_n_emails(n: int = 5):
        raise RuntimeError(
            "email_fetcher.fetch_latest_emails not found. Ensure Phase B is completed."
        )

try:
    from .classifier import classify_email
except Exception:
    def classify_email(email: Dict[str, Any]):
        raise RuntimeError(
            "classifier.classify_email not found. Ensure Phase C is completed."
        )

# --- Initialize SheetsLogger ---
SHEET_ID = "YOUR_GOOGLE_SHEET_ID"
logger = SheetsLogger(SHEET_ID, credentials_file="credentials.json")

# --- Webhook URL ---
WEBHOOK_URL = "YOUR_WEBHOOK_URL"

# --- Categories that should trigger webhook ---
WEBHOOK_CATEGORIES = ["Important", "Follow-up", "Urgent"]

# --- Extra workflow actions ---
WORKFLOW_ACTIONS = ["EMAIL_PROCESSED", "FOLLOW_UP_REQUIRED", "ARCHIVED", "NOT_INTERESTED"]


def run_pipeline(n: int = 5, use_model: bool = False):
    model_path = os.getenv("LLAMA_CPP_MODEL")  # optional: local LLaMA path
    summarizer = Summarizer(model_path=model_path)
    replier = ReplyGenerator(model_path=model_path)

    emails = fetch_last_n_emails(n)

    for i, email in enumerate(emails, start=1):
        body = email.get("body", "")
        subject = email.get("subject", "(no subject)")
        sender = email.get("from", "(unknown)")

        # --- Extract only the category ---
        result = classify_email(email)
        classification = result.get("category", str(result)) if isinstance(result, dict) else str(result)

        summary = summarizer.summarize(body, use_model=use_model)
        draft = replier.draft(summary, classification=classification, use_model=use_model)

        # --- Pretty output ---
        print("=" * 40)
        print(f"Email #{i} from: {sender}")
        print(f"Subject: {subject}")
        print(f"Classification: {classification}")
        print(f"Summary: {summary}")
        print("Draft reply:")
        print(draft.get("body", "(no draft body)"))
        print("Notes:", draft.get("notes", ""))
        print()

        # --- Determine workflow action ---
        workflow_action = "EMAIL_PROCESSED"  # default
        if classification in ["Important", "Follow-up"]:
            workflow_action = "FOLLOW_UP_REQUIRED"
        elif "spam" in subject.lower() or "promotion" in subject.lower():
            workflow_action = "NOT_INTERESTED"

        # --- Log to Google Sheets ---
        try:
            logger.log_activity(
                email_id=email.get("id", f"local-{i}"),
                subject=subject,
                sender=sender,
                category=classification,
                summary=summary,
                reply_draft=draft.get("body", "(no draft body)"),
                status=workflow_action,
                agent="local"
            )
        except Exception as e:
            print(f"⚠️ Failed to log email #{i}: {e}")

        # --- Trigger webhook if category matches ---
        if classification in WEBHOOK_CATEGORIES:
            try:
                payload = {
                    "email": {
                        "id": email.get("id", f"local-{i}"),
                        "subject": subject,
                        "sender": sender,
                        "category": classification,
                        "summary": summary,
                        "draft": draft.get("body", "(no draft body)"),
                        "notes": draft.get("notes", "")
                    },
                    "action": workflow_action
                }
                status = trigger_webhook_with_retry(WEBHOOK_URL, payload, retries=3, delay=2)
                if status:
                    print(f"Webhook sent for email {email.get('id', f'local-{i}')}, action: {workflow_action}, status: {status}")
                else:
                    print(f"⚠️ Webhook failed for email {email.get('id', f'local-{i}')}, action: {workflow_action}")
            except Exception as e:
                print(f"⚠️ Failed to trigger webhook for email #{i}: {e}")
        else:
            print(f"Skipping webhook for email {email.get('id', f'local-{i}')} (category: {classification})")

    print("✅ Pipeline completed.")


def main():
    parser = argparse.ArgumentParser(description="Run InboxPilot pipeline.")
    parser.add_argument("-n", type=int, default=5, help="Number of emails to fetch")
    parser.add_argument("--model", action="store_true", help="Use local model if available")
    args = parser.parse_args()

    run_pipeline(n=args.n, use_model=args.model)
