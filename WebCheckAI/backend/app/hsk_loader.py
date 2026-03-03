"""
HSK Vocabulary Loader
=====================
Load and parse HSK 1-5 JSON data files.
Provides cumulative vocabulary sets for level-based checking.
"""

import json
import os
from typing import Dict, Set, Optional

# Path to Data directory (relative to project root)
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "Data")

# Cache for loaded HSK data
_hsk_raw_data: Dict[int, list] = {}
_hsk_vocab_sets: Dict[int, Set[str]] = {}
_hsk_cumulative_sets: Dict[int, Set[str]] = {}

# Maps a word to its actual HSK level (for reporting)
_word_to_level: Dict[str, int] = {}


def _parse_hanzi(hanzi_str: str) -> list[str]:
    """
    Parse the hanzi field which may contain alternatives separated by '|'.
    Example: "爸爸 | 爸" -> ["爸爸", "爸"]
    """
    parts = hanzi_str.split("|")
    return [part.strip() for part in parts if part.strip()]


def load_hsk_data(force_reload: bool = False) -> None:
    """
    Load all HSK JSON files (hsk1.json ~ hsk5.json) into memory.
    Results are cached; use force_reload=True to refresh.
    """
    global _hsk_raw_data, _hsk_vocab_sets, _hsk_cumulative_sets, _word_to_level

    if _hsk_raw_data and not force_reload:
        return

    _hsk_raw_data = {}
    _hsk_vocab_sets = {}
    _hsk_cumulative_sets = {}
    _word_to_level = {}

    for level in range(1, 6):
        filepath = os.path.join(DATA_DIR, f"hsk{level}.json")
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"HSK data file not found: {filepath}")

        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        _hsk_raw_data[level] = data

        # Build vocabulary set for this level
        vocab_set: Set[str] = set()
        for entry in data:
            words = _parse_hanzi(entry["hanzi"])
            for word in words:
                vocab_set.add(word)
                # Only record the first (lowest) level for each word
                if word not in _word_to_level:
                    _word_to_level[word] = level

        _hsk_vocab_sets[level] = vocab_set

    # Build cumulative sets: level N includes all words from 1..N
    cumulative: Set[str] = set()
    for level in range(1, 6):
        cumulative = cumulative | _hsk_vocab_sets[level]
        _hsk_cumulative_sets[level] = cumulative.copy()


def get_vocabulary_set(level: int) -> Set[str]:
    """
    Get the cumulative vocabulary set for a given HSK level.
    Level 3 returns HSK1 ∪ HSK2 ∪ HSK3.

    Args:
        level: HSK level (1-5)

    Returns:
        Set of valid Chinese words for that level and below.
    """
    if level < 1 or level > 5:
        raise ValueError(f"HSK level must be 1-5, got {level}")

    load_hsk_data()
    return _hsk_cumulative_sets[level]


def get_single_level_set(level: int) -> Set[str]:
    """
    Get vocabulary set for a single HSK level only (non-cumulative).
    """
    if level < 1 or level > 5:
        raise ValueError(f"HSK level must be 1-5, got {level}")

    load_hsk_data()
    return _hsk_vocab_sets[level]


def get_word_level(word: str) -> Optional[int]:
    """
    Get the HSK level of a specific word.
    Returns None if the word is not in any HSK list.
    """
    load_hsk_data()
    return _word_to_level.get(word)


def get_level_stats() -> Dict[int, int]:
    """
    Get the number of vocabulary entries per HSK level.
    Returns dict like {1: 174, 2: 173, 3: 270, 4: 447, 5: 622}
    """
    load_hsk_data()
    return {level: len(vocab) for level, vocab in _hsk_vocab_sets.items()}


def get_cumulative_stats() -> Dict[int, int]:
    """
    Get the cumulative vocabulary count per level.
    Returns dict like {1: 174, 2: 347, 3: 617, ...}
    """
    load_hsk_data()
    return {level: len(vocab) for level, vocab in _hsk_cumulative_sets.items()}
