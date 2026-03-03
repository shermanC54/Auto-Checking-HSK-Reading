"""
Translation Interceptor v3.2 (Chinese -> Vietnamese)
=====================================================
Translates AI audit REASON fields from Chinese to Vietnamese.
Leaves QUOTE fields in original Chinese (passage excerpts).
Falls back to original text on failure.
"""

import re
from deep_translator import GoogleTranslator
from typing import Dict, Any, List

# Reusable translator instance
_translator = GoogleTranslator(source="zh-CN", target="vi")

# Simple regex to detect Chinese characters
_HAS_CHINESE = re.compile(r"[\u4e00-\u9fff]")


def _needs_translation(text: str) -> bool:
    """Check if text contains Chinese characters that need translation."""
    return bool(_HAS_CHINESE.search(text))


def _safe_translate(text: str) -> str:
    """Translate text if it contains Chinese; return as-is otherwise."""
    if not text or not isinstance(text, str) or not _needs_translation(text):
        return text
    try:
        result = _translator.translate(text)
        return result if result else text
    except Exception as e:
        print(f"[Translator] Warning: {e}")
        return text


def translate_v3_result(result: Dict[str, Any]) -> Dict[str, Any]:
    """
    Translate v3.2 nested result fields from Chinese to Vietnamese.
    ONLY translates 'reason' and 'paragraph_summaries'.
    'quote' is intentionally LEFT in original Chinese.
    """
    eval_keys = ["coherence", "vocabulary", "grammar", "question_quality", "naturalness"]
    for key in eval_keys:
        block = result.get(key)
        if isinstance(block, dict):
            # Translate reason (AI's analytical evaluation)
            if "reason" in block:
                block["reason"] = _safe_translate(block["reason"])
            # Legacy fallback: translate 'evidence' if reason doesn't exist
            elif "evidence" in block:
                block["evidence"] = _safe_translate(block["evidence"])
            # INTENTIONALLY do NOT translate 'quote' — it's original Chinese text

    # Translate paragraph summaries
    summaries = result.get("paragraph_summaries")
    if isinstance(summaries, list):
        result["paragraph_summaries"] = [_safe_translate(s) for s in summaries]

    return result
