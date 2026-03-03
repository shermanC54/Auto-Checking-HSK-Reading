"""
Similarity Checker (Jaccard + Jieba)
=====================================
Detects near-duplicate readings using Jaccard similarity on
jieba-tokenized word sets. Threshold: 85%.
"""

import jieba
from typing import List, Tuple


def calculate_similarity(text1: str, text2: str) -> float:
    """
    Calculate Jaccard similarity between two Chinese texts.

    1. Tokenize both texts using jieba (already initialized at startup).
    2. Convert token lists to Sets.
    3. Jaccard = |intersection| / |union|

    Returns a float between 0.0 and 1.0.
    """
    tokens1 = set(jieba.lcut(text1))
    tokens2 = set(jieba.lcut(text2))

    # Remove single-char punctuation/whitespace tokens
    tokens1 = {t for t in tokens1 if len(t.strip()) > 0}
    tokens2 = {t for t in tokens2 if len(t.strip()) > 0}

    if not tokens1 and not tokens2:
        return 1.0  # Both empty → identical
    if not tokens1 or not tokens2:
        return 0.0  # One empty, one not

    intersection = tokens1 & tokens2
    union = tokens1 | tokens2

    return len(intersection) / len(union)


def check_duplicate(content: str, existing_contents: List[str], threshold: float = 0.85) -> Tuple[bool, float]:
    """
    Check if `content` is a near-duplicate of any existing content.

    Args:
        content: The new article's content text.
        existing_contents: List of content strings from the same HSK level in DB.
        threshold: Similarity threshold (default 0.85 = 85%).

    Returns:
        (is_duplicate, highest_score)
    """
    highest = 0.0

    for existing in existing_contents:
        score = calculate_similarity(content, existing)
        if score > highest:
            highest = score
        if score > threshold:
            return (True, score)

    return (False, highest)
