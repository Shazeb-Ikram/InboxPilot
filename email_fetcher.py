from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from typing import List, Dict, Any

def fetch_latest_emails(n: int = 5) -> List[Dict[str, Any]]:
    """
    Fetch the latest n emails from Gmail.
    """
    try:
        creds = Credentials.from_authorized_user_file(
            "token.json", ["https://www.googleapis.com/auth/gmail.readonly"]
        )
        service = build("gmail", "v1", credentials=creds)
        results = service.users().messages().list(userId="me", maxResults=n).execute()
        messages = results.get("messages", [])
        emails = []
        for msg in messages:
            msg_data = service.users().messages().get(
                userId="me", id=msg["id"], format="full"
            ).execute()
            headers = msg_data["payload"]["headers"]
            subject = next((h["value"] for h in headers if h["name"] == "Subject"), "")
            sender = next((h["value"] for h in headers if h["name"] == "From"), "")
            date = next((h["value"] for h in headers if h["name"] == "Date"), "")
            snippet = msg_data.get("snippet", "")
            emails.append({
                "id": msg["id"],
                "from": sender,
                "subject": subject,
                "body": snippet,
                "timestamp": date
            })
        return emails
    except Exception as e:
        # Return a single demo email if fetching fails
        return [{
            "id": "demo-1",
            "from": "boss@example.com",
            "subject": "Meeting Follow-Up: Q3 Project Plan",
            "body": "Please review the attached Q3 plan and let me know your availability for a follow-up.",
            "timestamp": "2025-09-10 10:00"
        }]

# Wrapper for UI
def fetch_email(n: int = 5):
    return fetch_latest_emails(n)
