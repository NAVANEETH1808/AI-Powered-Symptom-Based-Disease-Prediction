import sys
import os
import requests
import json

BASE_URL = "http://127.0.0.1:5000"

def run_tests():
    print("=== STARTING PREDICTION BACKEND TESTS ===")
    
    # Test 1: Simple payload (symptom only)
    print("\nTest 1: Simple payload (symptom only)...")
    payload1 = {
        "symptom": "headache"
    }
    try:
        response = requests.post(f"{BASE_URL}/predict", json=payload1, timeout=60)
        print("Status Code:", response.status_code)
        if response.status_code != 200:
            print("FAILED: Test 1 returned status", response.status_code)
            print("Response:", response.text)
            return False
        
        data = response.json()
        if "matches" not in data or "ai_analysis" not in data:
            print("FAILED: Response structure is incorrect. Keys:", data.keys())
            return False
            
        # Verify Phase 8 additions exist and fall back safely
        if "recommendedDoctor" not in data or "doctorReason" not in data:
            print("FAILED: Phase 8 Doctor Recommendation keys missing in response. Keys:", data.keys())
            return False
            
        print("PASS: Simple payload returned successful prediction structure.")
        print(f"Matches count: {len(data['matches'])}")
        print(f"Recommended Specialist: {data['recommendedDoctor']} | Reasons: {data['doctorReason']}")
        if data['matches']:
            match = data['matches'][0]
            print(f"First Match: {match.get('Disease')} | Confidence: {match.get('confidence')}% | Reasons: {match.get('reasons')}")
    except Exception as e:
        print("FAILED: Test 1 connection/execution failed:", e)
        return False

    # Test 2: Full payload with all contextual parameters
    print("\nTest 2: Full payload with all contextual parameters...")
    payload2 = {
        "symptom": "headache, fever",
        "bodyPart": "head",
        "subBodyPart": "eyes",
        "feeling": "throbbing",
        "severity": "severe",
        "frequency": "constant",
        "duration": "2–3 days",
        "medicalHistory": ["hypertension", "diabetes"],
        "age": "65",
        "sex": "male"
    }
    try:
        response = requests.post(f"{BASE_URL}/predict", json=payload2, timeout=60)
        print("Status Code:", response.status_code)
        if response.status_code != 200:
            print("FAILED: Test 2 returned status", response.status_code)
            print("Response:", response.text)
            return False
            
        data = response.json()
        if "matches" not in data:
            print("FAILED: Response matches missing.")
            return False
            
        # Verify Phase 8 additions
        if "recommendedDoctor" not in data or "doctorReason" not in data:
            print("FAILED: Phase 8 Doctor Recommendation keys missing in Test 2.")
            return False
            
        print("PASS: Full payload returned successful prediction structure.")
        print(f"Matches count: {len(data['matches'])}")
        print(f"Recommended Specialist (Enriched): {data['recommendedDoctor']} | Reasons: {data['doctorReason']}")
        for idx, match in enumerate(data['matches']):
            conf = match.get('confidence')
            print(f"Match {idx+1}: {match.get('Disease')} | Confidence: {conf}% | Reasons: {match.get('reasons')}")
            if conf is not None:
                if not (10 <= conf <= 98):
                    print(f"FAILED: Confidence {conf}% is outside the safe limit of [10, 98]")
                    return False
    except Exception as e:
        print("FAILED: Test 2 execution failed:", e)
        return False

    # Test 3: Null/Missing fields
    print("\nTest 3: Missing optional/context fields check...")
    payload3 = {
        "symptom": "headache",
        "severity": None,
        "duration": "",
        "medicalHistory": None,
        "age": "invalid_age"
    }
    try:
        response = requests.post(f"{BASE_URL}/predict", json=payload3, timeout=60)
        print("Status Code:", response.status_code)
        if response.status_code != 200:
            print("FAILED: Test 3 returned status", response.status_code)
            print("Response:", response.text)
            return False
            
        data = response.json()
        print("PASS: Backend handles None/empty/invalid optional values without crashing.")
    except Exception as e:
        print("FAILED: Test 3 execution failed:", e)
        return False

    print("\n=== ALL BACKEND PREDICTION TESTS PASSED ===")
    return True

if __name__ == "__main__":
    run_tests()
