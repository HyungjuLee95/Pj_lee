from __future__ import annotations

import hashlib
import re


URL = re.compile(r"https?://\S+", re.IGNORECASE)
UUID = re.compile(r"\b[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\b", re.IGNORECASE)
HEX_ID = re.compile(r"\b[0-9a-f]{16,}\b", re.IGNORECASE)
NUMBER = re.compile(r"\b\d+\b")
SPACE = re.compile(r"\s+")


def normalize_error(error_text: str | None) -> tuple[str, str]:
    text = (error_text or "UNKNOWN_ERROR").strip().lower()
    text = URL.sub("<url>", text)
    text = UUID.sub("<uuid>", text)
    text = HEX_ID.sub("<id>", text)
    text = NUMBER.sub("<n>", text)
    text = SPACE.sub(" ", text)[:500]
    digest = hashlib.sha256(text.encode()).hexdigest()[:20]
    return digest, text

