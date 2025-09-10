"""
Module: reply_generator.py
Purpose: Generates draft replies to emails using LLaMA and rule-based guardrails.
Phase: D
"""

from typing import Optional, Dict

# Try import llama binding (optional)
try:
    from llama_cpp import Llama
    _HAS_LLAMA = True
except Exception:
    _HAS_LLAMA = False


class ReplyGenerator:
    def __init__(self, model_path: Optional[str] = None):
        self.model = None
        if _HAS_LLAMA and model_path:
            self.model = Llama(model_path=model_path)

    def generate(self, email_text: str, use_model: bool = False, max_tokens: int = 150) -> str:
        """
        Returns a short suggested reply. If use_model=True and model is available,
        uses Llama to generate the reply; otherwise uses a simple heuristic.
        """
        if self.model and use_model:
            prompt = f"Write a polite, professional reply to the following email:\n\n{email_text}\n\nReply:"
            resp = self.model.create(prompt=prompt, max_tokens=max_tokens)
            text_out = ""
            try:
                text_out = resp['choices'][0]['text'].strip()
            except Exception:
                text_out = ""
            return text_out if text_out else self.simple_reply(email_text)
        else:
            return self.simple_reply(email_text)

    def simple_reply(self, email_text: str) -> str:
        lower = email_text.lower()
        if "meeting" in lower:
            return "Thanks for reaching out. Yes, I’m available for a meeting. Please let me know a suitable time."
        elif "invoice" in lower or "payment" in lower:
            return "Thank you for the invoice. I will review it and get back to you shortly."
        elif "hello" in lower or "hi" in lower:
            return "Hello! Thanks for your message. I’ll follow up with more details soon."
        else:
            return "Thank you for your email. I’ll review it and get back to you."

    def draft(self, email_text: str, classification: Optional[str] = None, use_model: bool = False) -> Dict[str, str]:
        """
        Returns a dict with keys 'body' and 'notes' so main.py can use it directly.
        """
        body = self.generate(email_text, use_model=use_model)
        notes = f"Classification: {classification}" if classification else ""
        return {"body": body, "notes": notes}


# Convenience wrapper so UI can call this directly
def generate_reply(email_text: str) -> str:
    g = ReplyGenerator()
    return g.generate(email_text)
