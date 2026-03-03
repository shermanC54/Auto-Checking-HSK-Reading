"""
API Endpoint Test Script
========================
Tests the /api/check-reading and /api/rewrite-reading endpoints.
Run while the server is running on port 8000.
"""
import sys
import io
import json
import requests

# Force UTF-8 output on Windows
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

BASE_URL = "http://localhost:8000"

def test_health():
    print("=" * 60)
    print("  TEST: Health Check (GET /)")
    print("=" * 60)
    r = requests.get(f"{BASE_URL}/")
    print(f"  Status: {r.status_code}")
    print(f"  Body: {r.json()}")
    return r.status_code == 200

def test_check_reading():
    print("\n" + "=" * 60)
    print("  TEST: Check Reading (POST /api/check-reading)")
    print("=" * 60)
    
    with open("test_input.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    
    r = requests.post(f"{BASE_URL}/api/check-reading", json=data)
    result = r.json()
    
    print(f"  Status Code: {r.status_code}")
    print(f"  Response status: {result['status']}")
    print(f"  is_pass: {result['result']['is_pass']}")
    print(f"  score: {result['result']['score']}")
    print(f"  --- Criteria ---")
    for key, val in result['result']['criteria'].items():
        print(f"    {key}: {val}")
    print(f"  feedback: {result['result']['feedback_message']}")
    print(f"  has corrected version: {result['result']['ai_corrected_version'] is not None}")
    
    # Validate structure
    assert result["status"] == "success", "status should be 'success'"
    assert isinstance(result["result"]["is_pass"], bool), "is_pass should be bool"
    assert isinstance(result["result"]["score"], (int, float)), "score should be number"
    assert "vocabulary" in result["result"]["criteria"], "criteria should have vocabulary"
    assert "grammar" in result["result"]["criteria"], "criteria should have grammar"
    assert "logic" in result["result"]["criteria"], "criteria should have logic"
    assert "length" in result["result"]["criteria"], "criteria should have length"
    
    if result["result"]["is_pass"]:
        assert result["result"]["ai_corrected_version"] is not None, "pass should have corrected version"
    
    print("  [PASS] All structure assertions passed")
    return True

def test_rewrite_reading():
    print("\n" + "=" * 60)
    print("  TEST: Rewrite Reading (POST /api/rewrite-reading)")
    print("=" * 60)
    
    with open("test_input.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    
    r = requests.post(f"{BASE_URL}/api/rewrite-reading", json=data)
    result = r.json()
    
    print(f"  Status Code: {r.status_code}")
    print(f"  is_pass: {result['result']['is_pass']}")
    print(f"  score: {result['result']['score']}")
    print(f"  has corrected version: {result['result']['ai_corrected_version'] is not None}")
    
    # Rewrite should always pass
    assert result["result"]["is_pass"] == True, "rewrite should always pass"
    assert result["result"]["ai_corrected_version"] is not None, "rewrite must have corrected version"
    
    # Corrected version should match input structure
    cv = result["result"]["ai_corrected_version"]
    assert "id" in cv, "corrected should have id"
    assert "level" in cv, "corrected should have level"
    assert "content" in cv, "corrected should have content"
    assert "questions" in cv, "corrected should have questions"
    
    print("  [PASS] All structure assertions passed")
    return True

def test_validation_error():
    print("\n" + "=" * 60)
    print("  TEST: Validation Error (invalid level)")
    print("=" * 60)
    
    bad_data = {"id": "test", "level": 99, "title": "test", "content": "test"}
    r = requests.post(f"{BASE_URL}/api/check-reading", json=bad_data)
    
    print(f"  Status Code: {r.status_code}")
    print(f"  Expected 422, got {r.status_code}")
    
    passed = r.status_code == 422
    print(f"  [{'PASS' if passed else 'FAIL'}] Validation rejects invalid level")
    return passed

def main():
    results = []
    results.append(("Health Check", test_health()))
    results.append(("Check Reading", test_check_reading()))
    results.append(("Rewrite Reading", test_rewrite_reading()))
    results.append(("Validation Error", test_validation_error()))
    
    print("\n" + "=" * 60)
    print("  TEST SUMMARY")
    print("=" * 60)
    total = len(results)
    passed = sum(1 for _, p in results if p)
    for name, p in results:
        print(f"  [{'PASS' if p else 'FAIL'}] | {name}")
    print(f"\n  Total: {total} | Passed: {passed} | Failed: {total - passed}")
    
    return 0 if passed == total else 1

if __name__ == "__main__":
    sys.exit(main())
