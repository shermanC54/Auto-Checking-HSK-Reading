"""
Mock AI Functions
=================
Simulates AI hardware routing for the WebCheckAI system.
- mock_A55_AI_check: Simulates the 0.5B model on A55 board (HSK 1-3)
- mock_i7_AI_check:  Simulates the 9B model on i7 PC (HSK 4-5)
- mock_i7_AI_Rewrite: Simulates AI rewriting a failed reading
"""

import random
import copy
from typing import Dict, Any

from app.models import ReadingInput, CheckResult, CriteriaResult  # type: ignore[import]


def _build_vocab_criteria(rule_result: Dict[str, Any]) -> str:
    """Build vocabulary criteria string from rule-based check results."""
    out_of_level = rule_result.get("out_of_level_words", [])
    unknown = rule_result.get("unknown_words", [])
    total_issues = len(out_of_level) + len(unknown)

    if total_issues == 0:
        return "Pass - All vocabulary is within the target HSK level"

    parts = []
    if out_of_level:
        words_str = ", ".join(w["word"] for w in out_of_level[:5])
        parts.append(f"{len(out_of_level)} out-of-level word(s): {words_str}")
    if unknown:
        words_str = ", ".join(unknown[:5])
        parts.append(f"{len(unknown)} unknown word(s): {words_str}")

    return f"Fail - Contains {'; '.join(parts)}"


def _build_length_criteria(rule_result: Dict[str, Any]) -> str:
    """Build length criteria string from rule-based check results."""
    lc = rule_result.get("length_criteria", {})
    actual = lc.get("actual", 0)
    is_ok = lc.get("is_appropriate", False)
    level = rule_result.get("summary", {}).get("level", 0)

    if is_ok:
        return f"Pass - {actual} characters, fits HSK {level} standard ({lc.get('min', 0)}-{lc.get('max', 0)})"
    else:
        return f"Fail - {actual} characters, HSK {level} requires {lc.get('min', 0)}-{lc.get('max', 0)}"


def _generate_corrected_version(data: ReadingInput) -> Dict[str, Any]:
    """
    Generate a mock 'corrected' version of the input.
    In production this would be the AI's rewrite; here we return
    a slightly modified clone to simulate the behavior.
    """
    corrected = {
        "id": data.id,
        "level": data.level,
        "title": data.title,
        "content": data.content + "（已修正）",
        "audioUrl": data.audioUrl,
        "focusWords": data.focusWords,
        "questions": [q.model_dump() for q in data.questions],
    }
    return corrected


def mock_A55_AI_check(data: ReadingInput, rule_result: Dict[str, Any]) -> CheckResult:
    """
    Mock AI check simulating the 0.5B model on A55 hardware.
    Used for HSK levels 1, 2, 3.
    Randomly returns Pass or Fail.
    """
    # Determine pass/fail - weight toward pass if rule-based check is clean
    out_of_level_count = len(rule_result.get("out_of_level_words", []))
    length_ok = rule_result.get("length_criteria", {}).get("is_appropriate", False)

    # If rule-based finds issues, more likely to fail
    if out_of_level_count > 0 or not length_ok:
        is_pass = random.random() < 0.3  # 30% chance pass even with issues
    else:
        is_pass = random.random() < 0.8  # 80% chance pass if clean

    score = float(f"{random.uniform(7.0, 9.5):.1f}") if is_pass else float(f"{random.uniform(4.0, 6.5):.1f}")

    vocab_criteria = _build_vocab_criteria(rule_result)
    length_criteria = _build_length_criteria(rule_result)

    # Mock grammar and logic checks
    grammar_pass = (
        "Basic grammar structure is correct",
        "Sentence patterns match HSK level requirements",
    )
    grammar_fail = ("Some sentence structures are too complex for the target level",)
    logic_pass = (
        "Content logic is coherent and consistent",
        "Questions align well with the passage content",
    )
    logic_fail = ("The explanation for a question does not match the text content",)

    if is_pass:
        grammar = f"Pass - {random.choice(grammar_pass)}"
        logic = f"Pass - {random.choice(logic_pass)}"
    else:
        grammar = random.choice([f"Pass - {random.choice(grammar_pass)}", f"Fail - {random.choice(grammar_fail)}"])
        logic = random.choice([f"Pass - {random.choice(logic_pass)}", f"Fail - {random.choice(logic_fail)}"])

    criteria = CriteriaResult(
        vocabulary=vocab_criteria,
        grammar=grammar,
        logic=logic,
        length=length_criteria,
    )

    if is_pass:
        feedback = "The article meets HSK level requirements. Approved by A55 AI (0.5B model)."
        corrected = _generate_corrected_version(data)
    else:
        feedback = "The article has some issues. Please revise the vocabulary and structure. (Checked by A55 AI)"
        corrected = None

    return CheckResult(
        is_pass=is_pass,
        score=score,
        criteria=criteria,
        feedback_message=feedback,
        ai_corrected_version=corrected,
    )


def mock_i7_AI_check(data: ReadingInput, rule_result: Dict[str, Any]) -> CheckResult:
    """
    Mock AI check simulating the 9B model on i7 PC.
    Used for HSK levels 4, 5.
    Randomly returns Pass or Fail.
    """
    out_of_level_count = len(rule_result.get("out_of_level_words", []))
    length_ok = rule_result.get("length_criteria", {}).get("is_appropriate", False)

    if out_of_level_count > 0 or not length_ok:
        is_pass = random.random() < 0.25  # Stricter for higher levels
    else:
        is_pass = random.random() < 0.75

    score = float(f"{random.uniform(7.5, 10.0):.1f}") if is_pass else float(f"{random.uniform(3.5, 6.5):.1f}")

    vocab_criteria = _build_vocab_criteria(rule_result)
    length_criteria = _build_length_criteria(rule_result)

    grammar_pass = (
        "Advanced grammar patterns are used appropriately",
        "Complex sentence structures are well-formed",
    )
    grammar_fail = (
        "Several grammar structures exceed target HSK level complexity",
        "Passive voice and compound sentences need simplification",
    )
    logic_pass = (
        "Content logic is coherent with proper transitions",
        "All questions and explanations are consistent with the passage",
    )
    logic_fail = (
        "Logical flow between paragraphs needs improvement",
        "Question explanation does not accurately reflect passage content",
    )

    if is_pass:
        grammar = f"Pass - {random.choice(grammar_pass)}"
        logic = f"Pass - {random.choice(logic_pass)}"
    else:
        grammar = random.choice([f"Pass - {random.choice(grammar_pass)}", f"Fail - {random.choice(grammar_fail)}"])
        logic = random.choice([f"Pass - {random.choice(logic_pass)}", f"Fail - {random.choice(logic_fail)}"])

    criteria = CriteriaResult(
        vocabulary=vocab_criteria,
        grammar=grammar,
        logic=logic,
        length=length_criteria,
    )

    if is_pass:
        feedback = "The article meets advanced HSK level requirements. Approved by i7 AI (9B model)."
        corrected = _generate_corrected_version(data)
    else:
        feedback = "The article's logic or vocabulary has issues. Consider revising or using AI rewrite. (Checked by i7 AI)"
        corrected = None

    return CheckResult(
        is_pass=is_pass,
        score=score,
        criteria=criteria,
        feedback_message=feedback,
        ai_corrected_version=corrected,
    )


def mock_i7_AI_Rewrite(data: ReadingInput, rule_result: Dict[str, Any]) -> CheckResult:
    """
    Mock AI rewrite function.
    Simulates the i7 PC (9B model) automatically rewriting and fixing
    a failed reading passage. Always returns a Pass result with a corrected version.
    """
    vocab_criteria = _build_vocab_criteria(rule_result)
    length_criteria = _build_length_criteria(rule_result)

    # Rewrite always produces a "passing" result
    criteria = CriteriaResult(
        vocabulary="Pass - All out-of-level vocabulary has been replaced (AI rewritten)",
        grammar="Pass - Grammar has been adjusted to match target HSK level",
        logic="Pass - Content logic has been restructured for clarity",
        length=length_criteria if "Pass" in length_criteria else f"Pass - Text length adjusted to fit HSK {data.level} standard",
    )

    corrected = _generate_corrected_version(data)

    return CheckResult(
        is_pass=True,
        score=float(f"{random.uniform(8.0, 9.5):.1f}"),
        criteria=criteria,
        feedback_message="The article has been successfully rewritten by AI (i7 9B model). All issues have been addressed.",
        ai_corrected_version=corrected,
    )
