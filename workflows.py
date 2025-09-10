"""
Module: workflows.py
Purpose: Defines workflow automation and integration hooks (Zapier, n8n, Make).
Phase: G
"""

import requests
import time
from .sheets_logger import log_workflow_action

# <-- set your InboxPilot Google Sheet ID here
SHEET_ID = "YOUR_SHEET_ID"

def trigger_webhook(url: str, payload: dict):
    """
    Send a POST request to a webhook URL and log the result in Google Sheets.
    """
    try:
        response = requests.post(url, json=payload, timeout=10)
        if response.status_code == 200:
            log_workflow_action(payload, "SUCCESS", sheet_id=SHEET_ID)
        else:
            log_workflow_action(payload, f"FAILED ({response.status_code})", sheet_id=SHEET_ID)
        return response.status_code
    except Exception as e:
        log_workflow_action(payload, f"ERROR: {str(e)}", sheet_id=SHEET_ID)
        return None

def trigger_webhook_with_retry(url: str, payload: dict, retries: int = 3, delay: float = 2.0):
    """
    Trigger a webhook with automatic retries.
    
    Args:
        url: Webhook URL
        payload: JSON payload to send
        retries: number of retries on failure
        delay: seconds to wait between retries
    Returns:
        response status code (int) or None if failed after all retries
    """
    for attempt in range(1, retries + 1):
        try:
            status = trigger_webhook(url, payload)
            return status
        except Exception as e:
            print(f"⚠️ Attempt {attempt} failed to send webhook: {e}")
            if attempt < retries:
                print(f"Retrying in {delay} seconds...")
                time.sleep(delay)
            else:
                print("❌ All retry attempts failed.")
    return None
