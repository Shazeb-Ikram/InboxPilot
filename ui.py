import gradio as gr
import pandas as pd
from inboxpilot import email_fetcher, summarizer, reply_generator
from inboxpilot.classifier import predict_category
from inboxpilot.sheets_logger import SheetsLogger

# -------------------
# Initialize SheetsLogger
SHEET_ID = "YOUR_SHEET_ID"  # replace with your actual Google Sheet ID
logger = SheetsLogger(SHEET_ID, credentials_file="credentials.json")

def fetch_emails_ui(n):
    try:
        # Call the correct function
        emails = email_fetcher.fetch_email(n)
        # Convert to dataframe for Gradio
        df = pd.DataFrame([{
            "timestamp": e.get("timestamp", ""),
            "sender": e.get("from", ""),
            "subject": e.get("subject", ""),
            "snippet": e.get("body", "")
        } for e in emails])
        return df
    except Exception as e:
        return pd.DataFrame([{"timestamp": "", "sender": "Error", "subject": str(e), "snippet": ""}])

def classify_email_ui(email_text):
    return predict_category(email_text)

def summarize_reply_ui(email_text):
    try:
        summary = summarizer.summarize_email(email_text)
        reply = reply_generator.generate_reply(email_text)
        return summary, reply
    except Exception as e:
        return str(e), str(e)

def log_activity_ui(email_id, category, status, notes):
    try:
        # SheetsLogger expects more fields, so we provide placeholders
        logger.log_activity(
            email_id=email_id,
            subject="(from UI)",
            sender="(from UI)",
            category=category,
            summary="(from UI)",
            reply_draft="(from UI)",
            status=status,
            agent="gradio",
            notes=notes
        )
        return "✅ Logged successfully!"
    except Exception as e:
        return f"⚠️ Error: {e}"

# -------------------
# Gradio UI
with gr.Blocks() as app:
    with gr.Tabs():
        with gr.TabItem("Fetch Emails"):
            num_input = gr.Number(label="Number of emails to fetch", value=5)
            fetch_btn = gr.Button("Fetch Emails")
            fetch_output = gr.Dataframe(headers=["timestamp", "sender", "subject", "snippet"])
            fetch_btn.click(fetch_emails_ui, inputs=num_input, outputs=fetch_output)

        with gr.TabItem("Classify Email"):
            email_text_input = gr.Textbox(label="Paste email text here", lines=10)
            classify_btn = gr.Button("Classify Email")
            category_output = gr.Textbox(label="Predicted Category")
            classify_btn.click(classify_email_ui, inputs=email_text_input, outputs=category_output)

        with gr.TabItem("Summarize & Reply"):
            email_text_input_2 = gr.Textbox(label="Paste email text here", lines=10)
            summarize_btn = gr.Button("Summarize & Generate Reply")
            summary_output = gr.Textbox(label="Summary")
            reply_output = gr.Textbox(label="Suggested Reply")
            summarize_btn.click(summarize_reply_ui, inputs=email_text_input_2, outputs=[summary_output, reply_output])

        with gr.TabItem("Log Activity"):
            email_id_input = gr.Textbox(label="Email ID")
            category_input = gr.Textbox(label="Category")
            status_input = gr.Textbox(label="Status")
            notes_input = gr.Textbox(label="Notes")
            log_btn = gr.Button("Log Activity")
            log_output = gr.Textbox(label="Result")
            log_btn.click(log_activity_ui, inputs=[email_id_input, category_input, status_input, notes_input], outputs=log_output)

# -------------------
app.launch()
