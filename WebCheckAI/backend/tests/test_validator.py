"""
Test the Rule-Based Validator
==============================
Run: python -m tests.test_validator
"""

import sys, os, io

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.validator import validate_reading_rules


def print_result(name, result):
    status = "✅ PASS" if result["is_passed"] else "❌ FAIL"
    print(f"  {status} | {name}")
    if result["errors"]:
        for e in result["errors"]:
            print(f"         → {e}")
    print()


def test_valid_hsk3():
    """A well-formed HSK 3 reading should pass all rules."""
    # Build content that's 310-360 chars and includes mandatory patterns
    # ~330 Chinese characters (hanzi, excluding punctuation)
    content = (
        "我来中国已经两年了。我觉得中国是一个很有意思的国家。"
        "每天早上我都去学校学习中文，下午的时候我喜欢去公园散步。"
        "我认为学习中文很重要，因为中国越来越强大，所以很多人都想学中文。"
        "在学校里我结识了很多好朋友，他们都比我年轻，但是他们的中文说得更好。"
        "我们常常一起去吃饭，一起去旅游。中国的食物是最好吃的，特别是四川菜和广东菜。"
        "我每天都过得很开心，希望以后能在中国工作和生活。我的老师说我的进步非常大。"
        "去年夏天我和朋友一起去了北京旅游，我们参观了长城和故宫，北京的历史非常悠久。"
        "这里有很多值得看的地方，我拍了很多照片，回来以后给家人看，他们都说照片很漂亮。"
        "中国的城市发展得很快，到处都是新的建筑和商店，交通也很方便，地铁和公共汽车都很多。"
        "我觉得住在中国真是一个很好的选择，以后我要继续在这里学习和生活下去。"
    )
    data = {
        "id": "hsk3-reading-001",
        "level": 3,
        "title": "我的中国朋友",
        "content": content,
        "audioUrl": "/audio/hsk3-reading-001.mp3",
        "focusWords": ["已经", "觉得", "有意思"],
        "questions": [
            {"type": "detail", "question": "Q1", "options": ["A", "B", "C", "D"], "correctIndex": 0},
            {"type": "detail", "question": "Q2", "options": ["A", "B", "C", "D"], "correctIndex": 1},
            {"type": "detail", "question": "Q3", "options": ["A", "B", "C", "D"], "correctIndex": 2},
            {"type": "vocabulary", "question": "Q4", "options": ["A", "B", "C", "D"], "correctIndex": 3},
            {"type": "inference", "question": "Q5", "options": ["A", "B", "C", "D"], "correctIndex": 0},
            {"type": "main_idea", "question": "Q6", "options": ["A", "B", "C", "D"], "correctIndex": 1},
        ],
    }
    result = validate_reading_rules(data)
    print_result("Valid HSK 3 reading", result)
    return result["is_passed"]


def test_too_short():
    """Content too short for HSK 3 should fail."""
    data = {
        "id": "hsk3-short",
        "level": 3,
        "title": "短文",
        "content": "我来中国了。",
        "audioUrl": "/audio/hsk3-short.mp3",
        "focusWords": ["中国"],
        "questions": [],
    }
    result = validate_reading_rules(data)
    print_result("Too short content (should fail)", result)
    return not result["is_passed"]  # Expect failure


def test_missing_focus_words():
    """Focus words not in content should fail."""
    data = {
        "id": "hsk1-missing-fw",
        "level": 1,
        "title": "测试",
        "content": "今天天气很好。我有三个苹果。" * 5,
        "audioUrl": "/audio/hsk1-test.mp3",
        "focusWords": ["不存在的词"],
        "questions": [
            {"type": "detail", "question": "Q1", "options": ["A", "B", "C", "D"], "correctIndex": 0},
            {"type": "detail", "question": "Q2", "options": ["A", "B", "C", "D"], "correctIndex": 1},
            {"type": "detail", "question": "Q3", "options": ["A", "B", "C", "D"], "correctIndex": 2},
            {"type": "vocabulary", "question": "Q4", "options": ["A", "B", "C", "D"], "correctIndex": 3},
            {"type": "inference", "question": "Q5", "options": ["A", "B", "C", "D"], "correctIndex": 0},
        ],
    }
    result = validate_reading_rules(data)
    print_result("Missing focus word (should fail)", result)
    return not result["is_passed"]


def test_wrong_question_count():
    """Wrong number of questions should fail."""
    data = {
        "id": "hsk2-wrong-q",
        "level": 2,
        "title": "测试题目数量",
        "content": "今天我觉得天气比昨天好。我打算去公园。" * 10,
        "audioUrl": "/audio/hsk2-test.mp3",
        "focusWords": ["觉得", "比", "打算"],
        "questions": [
            {"type": "detail", "question": "Q1", "options": ["A", "B", "C", "D"], "correctIndex": 0},
        ],  # Only 1 question, HSK 2 needs 5
    }
    result = validate_reading_rules(data)
    print_result("Wrong question count for HSK 2 (should fail)", result)
    return not result["is_passed"]


def test_bad_options():
    """Question with != 4 options should fail."""
    data = {
        "id": "hsk1-bad-opts",
        "level": 1,
        "title": "选项错误",
        "content": "今天天气很好。我有三个苹果。" * 5,
        "audioUrl": "/audio/hsk1-test.mp3",
        "focusWords": ["今天", "三"],
        "questions": [
            {"type": "detail", "question": "Q1", "options": ["A", "B"], "correctIndex": 0},  # only 2
            {"type": "detail", "question": "Q2", "options": ["A", "B", "C", "D"], "correctIndex": 1},
            {"type": "detail", "question": "Q3", "options": ["A", "B", "C", "D"], "correctIndex": 2},
            {"type": "vocabulary", "question": "Q4", "options": ["A", "B", "C", "D"], "correctIndex": 3},
            {"type": "inference", "question": "Q5", "options": ["A", "B", "C", "D"], "correctIndex": 0},
        ],
    }
    result = validate_reading_rules(data)
    print_result("Bad options count (should fail)", result)
    return not result["is_passed"]


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  Rule-Based Validator Test Suite")
    print("=" * 60 + "\n")

    results = [
        ("Valid HSK 3", test_valid_hsk3()),
        ("Too short", test_too_short()),
        ("Missing focus words", test_missing_focus_words()),
        ("Wrong question count", test_wrong_question_count()),
        ("Bad options", test_bad_options()),
    ]

    print("=" * 60)
    passed = sum(1 for _, p in results if p)
    total = len(results)
    for name, p in results:
        print(f"  {'✅' if p else '❌'} {name}")
    print(f"\n  Total: {total} | Passed: {passed} | Failed: {total - passed}")
    print("=" * 60)
