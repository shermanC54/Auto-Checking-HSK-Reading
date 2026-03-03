"""
Rule-Based Validator
====================
Pre-filters reading comprehension JSONs using strict structural and
content rules BEFORE sending to the AI model. Saves ~70-85% of AI
compute on the ARM A55 board.

Returns { "is_passed": bool, "errors": list[str] }
"""

import re
from typing import Dict, List, Any


# ─── Character counting ─────────────────────────────────────────

_CHINESE_CHAR_RE = re.compile(r"[\u4e00-\u9fff]")


def _count_chars(text: str) -> int:
    """Count Chinese characters in text (excludes punctuation)."""
    return len(_CHINESE_CHAR_RE.findall(text))


# ─── Level-specific rules ───────────────────────────────────────

# Length constraints (Chinese character count)
LENGTH_RULES: Dict[int, Dict[str, int]] = {
    1: {"min": 70, "max": 130},
    2: {"min": 150, "max": 270},
    3: {"min": 270, "max": 380},
    4: {"min": 390, "max": 550},
    5: {"min": 600, "max": 850},
}

# Question count per level
QUESTION_COUNT: Dict[int, int] = {
    1: 5,
    2: 5,
    3: 6,
    4: 7,
    5: 8,
}

# Required question type distribution per level
# { type_name: exact_count }
QUESTION_TYPE_DIST: Dict[int, Dict[str, int]] = {
    1: {"detail": 3, "vocabulary": 1, "inference": 1},
    2: {"detail": 3, "inference": 1, "vocabulary": 1},
    3: {"detail": 3, "vocabulary": 1, "inference": 1, "main_idea": 1},
    4: {"detail": 3, "vocabulary": 1, "inference": 1, "main_idea": 1, "author_attitude": 1},
    5: {"detail": 3, "inference": 2, "vocabulary": 1, "main_idea": 1, "author_attitude": 1},
}

# Mandatory grammar/content patterns per level
# Each entry: (label, regex_pattern)
# Patterns are kept simple to avoid backtracking on ARM A55
MANDATORY_PATTERNS: Dict[int, List[tuple]] = {
    1: [
        ("Time expression (今天/明天/上午/下午)", r"(今天|明天|上午|下午)"),
        ("Number", r"[一二三四五六七八九十百千万0-9]"),
    ],
    2: [
        ("Time expression", r"(今天|明天|上午|下午|星期|点)"),
        ("Comparison (比)", r"比"),
        ("Opinion (觉得)", r"觉得"),
        ("Action plan (打算/准备)", r"(打算|准备)"),
    ],
    3: [
        ("Cause-effect (因为...所以 / 由于...因此)", r"(因为.*所以|由于.*因此)"),
        ("Comparison (比/更/最)", r"(比|更|最)"),
        ("Opinion (觉得/认为)", r"(觉得|认为)"),
    ],
    4: [
        ("Cause-effect (因为...所以 / 由于...因此)", r"(因为.*所以|由于.*因此)"),
        ("Concession (虽然...但是)", r"(虽然.*但是)"),
        ("Connector (不仅...而且 / 只要...就)", r"(不仅.*而且|只要.*就)"),
    ],
    5: [
        ("Cause-effect", r"(因为.*所以|由于.*因此|之所以.*是因为)"),
        ("Concession (虽然...但是 / 尽管...仍然)", r"(虽然.*但是|尽管.*仍然)"),
        ("Contrast (然而/相比之下/与其...不如)", r"(然而|相比之下|与其.*不如)"),
    ],
}


# ─── Main validation function ───────────────────────────────────

def validate_reading_rules(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate a reading comprehension JSON against strict HSK-level rules.

    Args:
        data: The reading input as a dict with keys:
              id, level, title, content, audioUrl, focusWords, questions

    Returns:
        {"is_passed": bool, "errors": list[str]}
    """
    errors: List[str] = []
    level = data.get("level", 0)
    content = data.get("content", "")
    focus_words = data.get("focusWords", [])
    questions = data.get("questions", [])
    audio_url = data.get("audioUrl", "")

    # ── Basic field presence ─────────────────────────────────
    if not data.get("id"):
        errors.append("Missing 'id' field.")
    if not content:
        errors.append("Missing or empty 'content' field.")
    if not data.get("title"):
        errors.append("Missing 'title' field.")
    if level not in range(1, 6):
        errors.append(f"Invalid HSK level: {level}. Must be 1-5.")
        # Can't continue level-specific checks without a valid level
        return {"is_passed": False, "errors": errors}

    # ── Audio URL format ─────────────────────────────────────
    if not audio_url:
        errors.append("Missing 'audioUrl' field.")
    elif not audio_url.startswith("/audio/"):
        errors.append(f"Invalid audioUrl format: '{audio_url}'. Must start with '/audio/'.")

    # ── Focus words presence in content ──────────────────────
    if not focus_words:
        errors.append("'focusWords' array is empty.")
    else:
        for word in focus_words:
            if word not in content:
                errors.append(f"Focus word '{word}' not found in content.")

    # ── Character length ─────────────────────────────────────
    char_count = _count_chars(content)
    length_rule = LENGTH_RULES[level]
    if char_count < length_rule["min"] or char_count > length_rule["max"]:
        errors.append(
            f"Content length ({char_count} chars) out of range for HSK {level}. "
            f"Required: {length_rule['min']}-{length_rule['max']}."
        )

    # ── Question count ───────────────────────────────────────
    expected_q_count = QUESTION_COUNT[level]
    actual_q_count = len(questions)
    if actual_q_count != expected_q_count:
        errors.append(
            f"HSK {level} requires exactly {expected_q_count} questions, got {actual_q_count}."
        )

    # ── Question structure validation ────────────────────────
    type_counts: Dict[str, int] = {}
    for i, q in enumerate(questions):
        q_num = i + 1

        # Must have exactly 4 options
        options = q.get("options", [])
        if len(options) != 4:
            errors.append(f"Q{q_num}: Must have exactly 4 options, got {len(options)}.")

        # correctIndex must be 0-3
        correct_idx = q.get("correctIndex")
        if correct_idx is None:
            errors.append(f"Q{q_num}: Missing 'correctIndex'.")
        elif not isinstance(correct_idx, int) or correct_idx < 0 or correct_idx > 3:
            errors.append(f"Q{q_num}: 'correctIndex' must be 0-3, got {correct_idx}.")

        # Must have question text
        if not q.get("question"):
            errors.append(f"Q{q_num}: Missing 'question' text.")

        # Track type distribution
        q_type = q.get("type", "")
        if not q_type:
            errors.append(f"Q{q_num}: Missing 'type' field.")
        else:
            type_counts[q_type] = type_counts.get(q_type, 0) + 1

    # ── Question type distribution ───────────────────────────
    expected_dist = QUESTION_TYPE_DIST[level]
    for q_type, expected_count in expected_dist.items():
        actual_count = type_counts.get(q_type, 0)
        if actual_count != expected_count:
            errors.append(
                f"HSK {level} requires {expected_count}x '{q_type}' questions, got {actual_count}."
            )

    # Check for unexpected types
    expected_types = set(expected_dist.keys())
    actual_types = set(type_counts.keys())
    unexpected = actual_types - expected_types
    if unexpected:
        errors.append(f"Unexpected question type(s): {', '.join(unexpected)}.")

    # ── Mandatory grammar/content patterns ───────────────────
    patterns = MANDATORY_PATTERNS.get(level, [])
    for label, pattern in patterns:
        if not re.search(pattern, content):
            errors.append(f"Missing mandatory pattern for HSK {level}: {label}.")

    return {
        "is_passed": len(errors) == 0,
        "errors": errors,
    }
