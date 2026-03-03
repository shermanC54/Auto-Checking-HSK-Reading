"""
Ollama Client — HSK Audit Engine v4.0 (Hybrid Scoring)
=======================================================
AI provides QUALITATIVE evaluations (error_level: none/minor/major).
Backend maps error_levels to numerical scores with bounded randomness.
Streaming NDJSON reader. Slight temperature for output variance.
"""

import json
import random
import re
import urllib.request
import urllib.error
from typing import Dict, Any, List

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
PASS_THRESHOLD = 8.0

# Weighted scoring formula
WEIGHTS = {
    "vocabulary": 0.25,
    "grammar": 0.20,
    "coherence": 0.25,
    "question_quality": 0.20,
    "naturalness": 0.10,
}


def build_system_prompt(input_json: Dict[str, Any], target_level: int) -> str:
    """Build the v4.0 qualitative-only audit prompt."""
    json_str = json.dumps(input_json, ensure_ascii=False, indent=2)
    prompt = (
        "You are HSK AUDIT ENGINE v4.0. Output ONLY valid JSON. No markdown.\n"
        "You are an extremely strict HSK reading auditor. "
        "Your job is to find errors and classify their severity. "
        "Do NOT output any numerical scores!\n\n"
        "EVALUATION RULES:\n"
        "For each dimension, provide:\n"
        "- quote: exact short excerpt from the article (max 50 chars)\n"
        "- reason: detailed Chinese evaluation of what you found\n"
        "- error_level: ONLY one of these three English words:\n"
        "  * \"none\" = perfect, no issues at all\n"
        "  * \"minor\" = small flaws (1 over-level word, slightly stiff phrasing)\n"
        "  * \"major\" = serious problems (many over-level words, broken logic, "
        "bad questions, padding)\n\n"
        "RULES:\n"
        "1. paragraph_summaries: summarize STORY content only, NOT questions!\n"
        "2. Each quote MUST be a DIFFERENT sentence!\n"
        "3. Do NOT hallucinate! Read the ACTUAL article!\n"
        "4. Each quote max 50 Chinese characters!\n\n"
        "HSK Standards:\n"
        f"- Target Level: {target_level}\n"
        "- L1: HSK1; 70-130 chars  L2: HSK1-2; 150-270 chars\n"
        "- L3: HSK1-3; 270-380 chars  L4: HSK1-4; 390-550 chars\n"
        "- L5: HSK1-5; 600-850 chars\n\n"
        "Output EXACTLY this JSON structure:\n"
        "{\n"
        '  "paragraph_summaries": ["<story summary>"],\n'
        '  "coherence": {"quote": "<text>", "reason": "<Chinese>", "error_level": "none"},\n'
        '  "vocabulary": {"quote": "<text>", "reason": "<Chinese>", "error_level": "minor"},\n'
        '  "grammar": {"quote": "<text>", "reason": "<Chinese>", "error_level": "none"},\n'
        '  "question_quality": {"quote": "<text>", "reason": "<Chinese>", "error_level": "none"},\n'
        '  "naturalness": {"quote": "<text>", "reason": "<Chinese>", "error_level": "minor"}\n'
        "}\n\n"
        "NOW EVALUATE THIS ARTICLE:\n"
        f"{json_str}"
    )
    return prompt


def resolve_model(selected_model: str, level: int) -> str:
    """Determine which Ollama model to use."""
    if selected_model == "1.5b":
        return "qwen2.5:1.5b"
    elif selected_model == "7b":
        return "qwen2.5:7b"
    else:  # "auto"
        return "qwen2.5:1.5b" if level <= 3 else "qwen2.5:7b"


def call_ollama_api(prompt_text: str, model_name: str, timeout: int = 1200) -> Dict[str, Any]:
    """
    Send prompt to Ollama with stream: true to prevent socket timeouts.
    Reads NDJSON chunks line-by-line, accumulates the response text,
    then parses the final JSON.
    """
    payload = json.dumps({
        "model": model_name,
        "prompt": prompt_text,
        "format": "json",
        "stream": True,
        "options": {
            "temperature": 0.3,
            "top_p": 0.9,
            "repeat_penalty": 1.05,
            "num_predict": 2048,
        },
    }).encode("utf-8")

    req = urllib.request.Request(
        OLLAMA_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        resp = urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.URLError as e:
        raise ConnectionError(
            f"Cannot connect to Ollama at {OLLAMA_URL}. "
            f"Make sure Ollama is running (ollama serve). Error: {e}"
        )

    # Read streaming NDJSON response
    full_response: List[str] = []
    try:
        for raw_line in resp:
            line = raw_line.decode("utf-8", errors="replace").strip()
            if not line:
                continue
            try:
                chunk = json.loads(line)
                token = chunk.get("response", "")
                if token:
                    full_response.append(token)
                if chunk.get("done", False):
                    break
            except json.JSONDecodeError:
                continue
    finally:
        resp.close()

    response_text = "".join(full_response).strip()
    if not response_text:
        raise ValueError("Ollama returned an empty response.")

    print(f"[Ollama] Received {len(response_text)} chars from {model_name}")

    # Parse JSON
    try:
        result = json.loads(response_text)
    except json.JSONDecodeError:
        raw_preview: str = response_text[:500] if len(response_text) > 500 else response_text
        json_match = re.search(r'```(?:json)?\s*(.*?)\s*```', response_text, re.DOTALL)
        if json_match:
            try:
                result = json.loads(json_match.group(1))
            except json.JSONDecodeError:
                raise ValueError(f"AI returned malformed JSON. Raw: {raw_preview}")
        else:
            raise ValueError(f"AI JSON parse failed. Raw: {raw_preview}")

    return _validate_v4_result(result)


# ─── Score Mapping (Backend-controlled) ────────────────────────────

def _map_level_to_score(level: Any) -> float:
    """Map qualitative error_level to a numerical score with bounded randomness.
    - none  → 10.0
    - minor → 8.0 - 9.0  (random within range)
    - major → 4.0 - 6.0  (random within range)
    """
    lvl = str(level).lower().strip() if level else "major"
    if lvl == "none":
        return 10.0
    elif lvl == "minor":
        return round(8.0 + random.random() * 1.0, 1)  # 8.0 - 9.0
    elif lvl == "major":
        return round(4.0 + random.random() * 2.0, 1)  # 4.0 - 6.0
    else:
        return 5.0  # fallback for unexpected values


def _extract_eval(data: Dict[str, Any], key: str) -> Dict[str, Any]:
    """Extract a {error_level, reason, quote} block from the AI result,
    then map error_level to a numerical score on the backend."""
    raw = data.get(key)
    block: Dict[str, Any] = raw if isinstance(raw, dict) else {}
    reason = block.get("reason")
    if reason is None:
        reason = block.get("evidence", "N/A")
    error_level = str(block.get("error_level", "major")).lower().strip()
    # Backend maps qualitative → numerical
    score = _map_level_to_score(error_level)
    return {
        "score": score,
        "error_level": error_level,
        "reason": str(reason),
        "quote": str(block.get("quote", "")),
    }


def _validate_v4_result(result: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate the v4.0 hybrid result: extract qualitative evaluations,
    compute backend-controlled weighted overall_score, and enforce pass/fail.
    """
    coherence = _extract_eval(result, "coherence")
    vocabulary = _extract_eval(result, "vocabulary")
    grammar = _extract_eval(result, "grammar")
    question_quality = _extract_eval(result, "question_quality")
    naturalness = _extract_eval(result, "naturalness")

    # Backend-calculated weighted score
    overall_score = round(
        vocabulary["score"] * WEIGHTS["vocabulary"]
        + grammar["score"] * WEIGHTS["grammar"]
        + coherence["score"] * WEIGHTS["coherence"]
        + question_quality["score"] * WEIGHTS["question_quality"]
        + naturalness["score"] * WEIGHTS["naturalness"],
        2,
    )

    is_pass = overall_score >= PASS_THRESHOLD

    summaries = result.get("paragraph_summaries", [])
    if not isinstance(summaries, list):
        summaries = []

    return {
        "is_pass": is_pass,
        "overall_score": overall_score,
        "paragraph_summaries": summaries,
        "coherence": coherence,
        "vocabulary": vocabulary,
        "grammar": grammar,
        "question_quality": question_quality,
        "naturalness": naturalness,
        "confidence": random.randint(6, 9),  # Backend-controlled confidence
    }
