"""
Vocabulary Checker
==================
Core rule-based logic to check Chinese text vocabulary against HSK levels.
Uses jieba for word segmentation and HSK data for level validation.
"""

import re
import jieba
from typing import Dict, List, Any

from app.hsk_loader import get_vocabulary_set, get_word_level, load_hsk_data

# Character length criteria per HSK level (based on actual HSK exam standards)
LENGTH_CRITERIA: Dict[int, Dict[str, int]] = {
    1: {"min": 70, "max": 130},
    2: {"min": 150, "max": 270},
    3: {"min": 270, "max": 380},
    4: {"min": 390, "max": 550},
    5: {"min": 600, "max": 850},
}

# Regex to match Chinese characters (CJK Unified Ideographs)
_CHINESE_CHAR_RE = re.compile(r"[\u4e00-\u9fff]")

# Regex to match punctuation, whitespace, digits, and non-Chinese chars
_NON_WORD_RE = re.compile(r"^[\s\d\W]+$", re.UNICODE)


def _is_chinese_word(word: str) -> bool:
    """Check if a word contains at least one Chinese character."""
    return bool(_CHINESE_CHAR_RE.search(word))


def _count_chinese_chars(text: str) -> int:
    """Count the number of Chinese characters in text."""
    return len(_CHINESE_CHAR_RE.findall(text))


def check_vocabulary(text: str, level: int) -> Dict[str, Any]:
    """
    Analyze Chinese text vocabulary against a specified HSK level.

    Uses jieba to segment the text, then checks each word against
    the cumulative HSK vocabulary set (HSK 1 through the specified level).

    Args:
        text: Chinese reading text to analyze.
        level: Target HSK level (1-5). Words from HSK 1 up to this level
               are considered valid.

    Returns:
        Dictionary containing:
        - total_words: total segmented Chinese words
        - total_chars: total Chinese character count
        - valid_words: list of words within the target HSK range
        - out_of_level_words: list of dicts with word info for over-level words
        - unknown_words: words not found in any HSK level
        - length_criteria: {min, max, actual, is_appropriate}
        - summary: quick stats overview
    """
    if level < 1 or level > 5:
        raise ValueError(f"HSK level must be 1-5, got {level}")

    # Ensure HSK data is loaded
    load_hsk_data()

    # Get the valid vocabulary set for this level
    valid_vocab = get_vocabulary_set(level)

    # Segment text using jieba
    words = list(jieba.cut(text))

    # Filter to only Chinese words
    chinese_words = [w for w in words if _is_chinese_word(w)]

    # Classify each word
    valid_words: List[str] = []
    out_of_level_words: List[Dict[str, Any]] = []
    unknown_words: List[str] = []

    # Track unique words to avoid duplicate reporting
    seen_out_of_level = set()
    seen_unknown = set()

    for word in chinese_words:
        if word in valid_vocab:
            valid_words.append(word)
        else:
            actual_level = get_word_level(word)
            if actual_level is not None:
                # Word exists in HSK but at a higher level
                if word not in seen_out_of_level:
                    out_of_level_words.append({
                        "word": word,
                        "actual_level": actual_level,
                        "target_level": level,
                    })
                    seen_out_of_level.add(word)
            else:
                # Word not in any HSK list
                if word not in seen_unknown:
                    unknown_words.append(word)
                    seen_unknown.add(word)

    # Count Chinese characters
    total_chars = _count_chinese_chars(text)

    # Check length appropriateness
    criteria = LENGTH_CRITERIA[level]
    is_length_appropriate = criteria["min"] <= total_chars <= criteria["max"]

    return {
        "total_words": len(chinese_words),
        "total_chars": total_chars,
        "valid_words": valid_words,
        "out_of_level_words": out_of_level_words,
        "unknown_words": unknown_words,
        "length_criteria": {
            "min": criteria["min"],
            "max": criteria["max"],
            "actual": total_chars,
            "is_appropriate": is_length_appropriate,
        },
        "summary": {
            "total_segmented_words": len(chinese_words),
            "valid_count": len(valid_words),
            "out_of_level_count": len(out_of_level_words),
            "unknown_count": len(unknown_words),
            "char_count": total_chars,
            "level": level,
        },
    }
