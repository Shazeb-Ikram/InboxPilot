# InboxPilot — AI Email Assistant

InboxPilot is a free, open-source AI assistant that helps professionals manage their inboxes more efficiently. It fetches emails from Gmail, classifies them, summarizes long threads, drafts context-aware replies, and logs everything into Google Sheets. It can also trigger automation workflows (via n8n, Zapier, or Make) so teams can turn emails into CRM entries, Slack alerts, or calendar reminders.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## Features
- Secure Gmail integration (OAuth2)
- Rule-based + LLaMA-backed classification (Lead, Support, Follow-up, Spam, Other)
- Summarization of long emails for quick reading
- Natural reply drafting with tone and language options
- Logs activity to Google Sheets for tracking and workflows
- Web dashboard (Gradio) for reviewing drafts and approving replies
- Optional integration examples for n8n, Zapier, and Make

---

## Screenshots

**InboxPilot Dashboard (Gradio UI)**  
![Dashboard screenshot](docs/ui.png)

**Logged email data in Google Sheets**  
![Sheets screenshot](docs/sheets.png)

**Backend view (VS Code)**  
![VS Code backend screenshot](docs/vscode.png)

---

## Quick start (developer)
> These are the minimal commands to run the dashboard locally. See the `docs/` folder for full setup instructions (Gmail OAuth, model setup).

```bash
# create virtual environment (if not already)
python3 -m venv .venv
source .venv/bin/activate

# install dependencies once
pip install -r requirements.txt

# launch the Gradio UI
python -m inboxpilot.ui
