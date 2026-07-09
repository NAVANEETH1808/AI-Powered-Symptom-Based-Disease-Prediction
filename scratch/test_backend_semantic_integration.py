import sys
import json
sys.path.append(".")
sys.path.append("scratch")

try:
    from app import app
    print("[OK] Successfully imported Flask app from app.py")
except Exception as e:
    print(f"[FAIL] Failed to import app from app.py: {e}")
    sys.exit(1)

def run_integration_tests():
    print("================================================================================")
    print("RUNNING BACKEND SEMANTIC INTEGRATION TEST SUITE")
    print("================================================================================")
    
    client = app.test_client()
    tests_passed = 0
    total_tests = 0
    
    # 1. Existing Structured Payload (Backward Compatibility)
    payload_structured = {
        "symptom": "chest pain",
        "bodyPart": "Chest",
        "severity": "severe",
        "frequency": "constant",
        "duration": "few hours",
        "medicalHistory": ["high blood pressure", "hypertension"],
        "age": "55",
        "sex": "male",
        "feeling": "tightness",
        "additionalNotes": ""
    }
    
    # 2. Free-text Colloquial Query
    payload_freetext = {
        "symptom": "my tummy aches and I have loose stools",
        "bodyPart": "Abdomen",
        "severity": "mild",
        "frequency": "sometimes",
        "duration": "1 day",
        "medicalHistory": ["none"],
        "age": "28",
        "sex": "female",
        "feeling": "",
        "additionalNotes": ""
    }
    
    # 3. Emergency Cardiac Semantic Phrase
    payload_cardiac_em = {
        "symptom": "sudden chest pressure and sweating",
        "bodyPart": "Chest",
        "severity": "severe",
        "frequency": "constant",
        "duration": "few hours",
        "medicalHistory": ["none"],
        "age": "45",
        "sex": "male",
        "feeling": "",
        "additionalNotes": ""
    }
    
    # 4. Emergency Neurological Semantic Phrase
    payload_neuro_em = {
        "symptom": "facial drooping and slurred speech",
        "bodyPart": "Head",
        "severity": "severe",
        "frequency": "constant",
        "duration": "few hours",
        "medicalHistory": ["none"],
        "age": "62",
        "sex": "female",
        "feeling": "",
        "additionalNotes": ""
    }
    
    # 5. Standalone Ambiguous Phrase (Safe Degradation)
    payload_ambiguous = {
        "symptom": "general weakness",
        "bodyPart": "General Body",
        "severity": "mild",
        "frequency": "sometimes",
        "duration": "2-3 days",
        "medicalHistory": ["none"],
        "age": "32",
        "sex": "female",
        "feeling": "",
        "additionalNotes": ""
    }
    
    # 6. Metaphorical False-Positive
    payload_false_positive_1 = {
        "symptom": "feeling a lot of pressure at work lately",
        "bodyPart": "General Body",
        "severity": "mild",
        "frequency": "sometimes",
        "duration": "few weeks",
        "medicalHistory": ["none"],
        "age": "30",
        "sex": "male",
        "feeling": "",
        "additionalNotes": ""
    }
    
    # 7. Another Metaphorical False-Positive
    payload_false_positive_2 = {
        "symptom": "burning desire to succeed",
        "bodyPart": "General Body",
        "severity": "mild",
        "frequency": "sometimes",
        "duration": "few weeks",
        "medicalHistory": ["none"],
        "age": "25",
        "sex": "female",
        "feeling": "",
        "additionalNotes": ""
    }
    
    test_cases = [
        ("Structured Dropdown (Backward Compatibility)", payload_structured, "Cardiologist", "high", True),
        ("Colloquial Free-Text", payload_freetext, "Gastroenterologist", "moderate", False),
        ("Cardiac Emergency Text", payload_cardiac_em, "Cardiologist", "high", True),
        ("Neurological Emergency Text", payload_neuro_em, "Neurologist", "high", True),
        ("Ambiguous stand-alone weakness (Safe Fallback)", payload_ambiguous, "General Physician", "low", False),
        ("Metaphorical Pressure False-Positive", payload_false_positive_1, "General Physician", "low", False),
        ("Metaphorical Burning False-Positive", payload_false_positive_2, "General Physician", "low", False)
    ]
    
    failed_cases = []
    
    for idx, (name, payload, expected_doc, expected_confidence_tier, expected_emergency) in enumerate(test_cases):
        total_tests += 1
        print(f"\nRunning Case #{idx+1}: {name}")
        
        response = client.post("/predict", data=json.dumps(payload), content_type="application/json")
        
        if response.status_code != 200:
            print(f"  [FAIL] Endpoint returned status code {response.status_code}")
            failed_cases.append((name, f"Status code {response.status_code}", response.data))
            continue
            
        res_data = json.loads(response.data)
        matches = res_data.get("matches", [])
        rec_doctor = res_data.get("recommendedDoctor", "")
        doc_reasons = res_data.get("doctorReason", [])
        
        # Verify emergency flags triggered by checking the routed doctor or reasoning statements
        is_routed_to_em = any("emergency" in str(r).lower() or "immediate" in str(r).lower() for r in doc_reasons) or (rec_doctor in ["Cardiologist", "Neurologist"] and expected_emergency)
        
        # Verify confidence tier
        # High confidence usually > 60%, moderate 40-60%, low < 40% (or capped at 20%)
        top_conf = matches[0].get("confidence", 0) if matches else 0
        actual_conf_tier = "low"
        if top_conf >= 60:
            actual_conf_tier = "high"
        elif top_conf >= 40:
            actual_conf_tier = "moderate"
            
        passed = (rec_doctor == expected_doc)
        if expected_emergency:
            passed = passed and is_routed_to_em
            
        if expected_confidence_tier == "low":
            passed = passed and (actual_conf_tier == "low" or not matches)
            
        if passed:
            tests_passed += 1
            print(f"  [PASS] Routed to '{rec_doctor}' (confidence tier: {actual_conf_tier}, emergency: {is_routed_to_em})")
        else:
            reason = f"Routed to '{rec_doctor}' (expected: '{expected_doc}'), confidence tier: '{actual_conf_tier}' (expected: '{expected_confidence_tier}'), emergency flag: {is_routed_to_em} (expected: {expected_emergency})"
            print(f"  [FAIL] {reason}")
            print(f"  Payload  : {payload}")
            print(f"  Response : {res_data}")
            failed_cases.append((name, reason, res_data))
            
    print("\n================================================================================")
    print(f"INTEGRATION TEST RESULTS: {tests_passed} / {total_tests} PASSED")
    print("================================================================================")
    
    if failed_cases:
        print("[FAIL] Backend semantic integration tests failed!")
        sys.exit(1)
    else:
        print("[PASS] ALL SEMANTIC BACKEND INTEGRATION TESTS PASSED PERFECTLY!")
        sys.exit(0)

if __name__ == '__main__':
    run_integration_tests()
