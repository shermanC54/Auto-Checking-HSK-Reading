"""
Test Script for Vocabulary Checker
===================================
Run directly: python -m tests.test_vocab_checker
"""

import sys
import os
import io

# Force UTF-8 output on Windows
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.hsk_loader import (
    load_hsk_data,
    get_vocabulary_set,
    get_single_level_set,
    get_word_level,
    get_level_stats,
    get_cumulative_stats,
)
from app.vocab_checker import check_vocabulary, _count_chinese_chars


def print_header(title: str):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")


def print_result(name: str, passed: bool, detail: str = ""):
    status = "[PASS]" if passed else "[FAIL]"
    print(f"  {status} | {name}")
    if detail:
        print(f"         → {detail}")


def test_hsk_data_loading():
    """Test that all HSK data files load correctly."""
    print_header("TEST 1: HSK Data Loading")

    try:
        load_hsk_data(force_reload=True)
        stats = get_level_stats()

        all_loaded = True
        for level in range(1, 6):
            count = stats.get(level, 0)
            passed = count > 0
            if not passed:
                all_loaded = False
            print_result(
                f"HSK {level} loaded",
                passed,
                f"{count} unique words"
            )

        # Check cumulative stats
        cum_stats = get_cumulative_stats()
        for level in range(2, 6):
            passed = cum_stats[level] > cum_stats[level - 1]
            print_result(
                f"HSK {level} cumulative > HSK {level-1}",
                passed,
                f"HSK{level}: {cum_stats[level]} > HSK{level-1}: {cum_stats[level-1]}"
            )

        return all_loaded
    except Exception as e:
        print_result("HSK data loading", False, str(e))
        return False


def test_vocabulary_sets():
    """Test vocabulary set operations."""
    print_header("TEST 2: Vocabulary Set Operations")

    load_hsk_data()
    all_passed = True

    # Test: HSK 1 word should be in cumulative sets 1-5
    hsk1_set = get_single_level_set(1)
    sample_word = next(iter(hsk1_set))  # Get any HSK1 word

    for level in range(1, 6):
        cum_set = get_vocabulary_set(level)
        passed = sample_word in cum_set
        if not passed:
            all_passed = False
        print_result(
            f"HSK1 word '{sample_word}' in cumulative level {level}",
            passed,
        )

    # Test: Known words have correct levels
    test_cases = [
        ("爱", 1),       # HSK 1 word
        ("北京", 1),     # HSK 1 word
    ]
    for word, expected_level in test_cases:
        actual = get_word_level(word)
        passed = actual == expected_level
        if not passed:
            all_passed = False
        print_result(
            f"Word '{word}' is HSK {expected_level}",
            passed,
            f"got HSK {actual}" if not passed else ""
        )

    # Test: Cumulative set for level N contains all from level N-1
    for level in range(2, 6):
        prev_set = get_vocabulary_set(level - 1)
        curr_set = get_vocabulary_set(level)
        passed = prev_set.issubset(curr_set)
        if not passed:
            all_passed = False
            missing = prev_set - curr_set
            print_result(
                f"HSK {level} cumulative ⊇ HSK {level-1}",
                passed,
                f"Missing: {', '.join(sorted(missing))}..."
            )
        else:
            print_result(
                f"HSK {level} cumulative ⊇ HSK {level-1}",
                passed,
            )

    return all_passed


def test_check_vocabulary_basic():
    """Test basic vocabulary checking with simple text."""
    print_header("TEST 3: Basic Vocabulary Check")

    all_passed = True

    # HSK1 level text - all words should be valid
    hsk1_text = "我喜欢吃苹果。今天天气很好。"
    result = check_vocabulary(hsk1_text, 1)

    passed = result["total_chars"] > 0
    if not passed:
        all_passed = False
    print_result(
        "Character count works",
        passed,
        f"Found {result['total_chars']} characters"
    )

    passed = result["total_words"] > 0
    if not passed:
        all_passed = False
    print_result(
        "Word segmentation works",
        passed,
        f"Found {result['total_words']} words"
    )

    print(f"\n  --- Segmentation details for: '{hsk1_text}' ---")
    print(f"  Valid words: {result['valid_words']}")
    print(f"  Out of level: {result['out_of_level_words']}")
    print(f"  Unknown: {result['unknown_words']}")

    return all_passed


def test_out_of_level_detection():
    """Test that out-of-level words are correctly detected."""
    print_header("TEST 4: Out-of-Level Word Detection")

    all_passed = True

    # Text with mixed HSK levels - check at HSK 1
    # "经济" is HSK4, "发展" is HSK4+ level word
    mixed_text = "我喜欢看书。经济发展很快。"
    result = check_vocabulary(mixed_text, 1)

    # Should have some out-of-level or unknown words
    has_issues = len(result["out_of_level_words"]) > 0 or len(result["unknown_words"]) > 0
    passed = has_issues
    if not passed:
        all_passed = False
    print_result(
        "Detects words beyond HSK 1",
        passed,
        f"Out-of-level: {len(result['out_of_level_words'])}, Unknown: {len(result['unknown_words'])}"
    )

    if result["out_of_level_words"]:
        for w in result["out_of_level_words"]:
            print(f"         → '{w['word']}' is HSK {w['actual_level']} (target: HSK {w['target_level']})")

    if result["unknown_words"]:
        print(f"         → Unknown words: {result['unknown_words']}")

    return all_passed


def test_length_check():
    """Test text length appropriateness checking."""
    print_header("TEST 5: Length Appropriateness Check")

    all_passed = True

    # Short text for HSK 1 (should be under min: 80)
    short_text = "我很好。"
    result = check_vocabulary(short_text, 1)
    passed = not result["length_criteria"]["is_appropriate"]
    if not passed:
        all_passed = False
    print_result(
        "Short text detected as inappropriate for HSK 1",
        passed,
        f"Actual: {result['length_criteria']['actual']} chars, "
        f"Range: {result['length_criteria']['min']}-{result['length_criteria']['max']}"
    )

    # Character count test
    test_text = "你好世界"
    count = _count_chinese_chars(test_text)
    passed = count == 4
    if not passed:
        all_passed = False
    print_result(
        "Chinese character counting",
        passed,
        f"'你好世界' = {count} chars (expected 4)"
    )

    return all_passed


def main():
    print("\n" + "="*60)
    print("  WebCheckAI - Vocabulary Checker Test Suite")
    print("="*60)

    results = []
    results.append(("HSK Data Loading", test_hsk_data_loading()))
    results.append(("Vocabulary Sets", test_vocabulary_sets()))
    results.append(("Basic Vocab Check", test_check_vocabulary_basic()))
    results.append(("Out-of-Level Detection", test_out_of_level_detection()))
    results.append(("Length Check", test_length_check()))

    # Summary
    print_header("TEST SUMMARY")
    total = len(results)
    passed = sum(1 for _, p in results if p)
    failed = total - passed

    for name, p in results:
        status = "✅ PASS" if p else "❌ FAIL"
        print(f"  {status} | {name}")

    print(f"\n  Total: {total} | Passed: {passed} | Failed: {failed}")

    if failed == 0:
        print("\n  >>> All tests passed!")
    else:
        print(f"\n  >>> {failed} test(s) failed!")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
