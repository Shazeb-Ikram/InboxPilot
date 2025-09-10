"""
Module: summarizer.py
Purpose: Summarizes email threads into short, readable text.
Phase: D
"""

import os
import re
from typing import Optional

# Try import llama binding (optional)
try:
    from llama_cpp import Llama
    _HAS_LLAMA = True
except Exception:
    _HAS_LLAMA = False

def strip_quoted_and_signature(text: str) -> str:
    # Remove common quoted blocks and signatures heuristically
    text = re.sub(r'(?m)^\>.*$', '', text)  # lines starting with '>'
    text = re.sub(r'On .*wrote:.*', '', text, flags=re.S)  # "On ... wrote:"
    parts = re.split(r'(?m)(--\s*$|Regards,|Best regards,|Kind regards,|Sincerely,)', text, flags=re.I)
    return parts[0].strip()

def simple_summary(text: str, max_sentences: int = 2) -> str:
    t = strip_quoted_and_signature(text)
    t = re.sub(r'\s+', ' ', t).strip()
    if not t:
        return ''
    # naive sentence split
    sentences = re.split(r'(?<=[.!?])\s+', t)
    return ' '.join(sentences[:max_sentences]).strip()

class Summarizer:
    def __init__(self, model_path: Optional[str] = None):
        self.model = None
        if _HAS_LLAMA and model_path:
            self.model = Llama(model_path=model_path)

    def summarize(self, text: str, use_model: bool = False, max_tokens: int = 150) -> str:
        """
        Returns a short (2-sentence) summary. If use_model=True and model is available,
        uses Llama to generate the summary; otherwise uses simple rule-based summary.
        """
        if self.model and use_model:
            prompt = f"Summarize the following email into 2 concise sentences:\n\n{text}\n\nSummary:"
            resp = self.model.create(prompt=prompt, max_tokens=max_tokens)
            text_out = ''
            try:
                text_out = resp['choices'][0]['text'].strip()
            except Exception:
                text_out = ''
            return text_out if text_out else simple_summary(text)
        else:
            return simple_summary(text)

# ---- Compatibility wrapper for old UI calls ----
_summarizer = Summarizer()

def summarize_email(text: str) -> str:
    """Wrapper so UI can call summarizer.summarize_email"""
    return _summarizer.summarize(text)

# Convenience wrapper so UI can call this directly
def summarize_email(email_text: str) -> str:
    s = Summarizer()
    return s.summarize(email_text)
