import sys
from semantic_normalizer import SemanticNormalizer

def run_test_suite():
    print("================================================================================")
    print("RUNNING MEDIC CLINICAL SEMANTIC REASONING TEST SUITE")
    print("================================================================================")
    
    normalizer = SemanticNormalizer()
    tests_passed = 0
    total_tests = 0
    
    # Define test cases
    test_cases = [
        # 1. Colloquial / Patient-Friendly Phrasing
        {
            "query": "i have a bad tummy ache",
            "expected_canonical": "abdominal pain",
            "confidence": "high",
            "category": "Colloquial Phrasing"
        },
        {
            "query": "it hurts to pee a lot",
            "expected_canonical": "painful urination",
            "confidence": "high",
            "category": "Colloquial Phrasing"
        },
        {
            "query": "feeling like pins and needles all over my arms",
            "expected_canonical": "tingling sensation",
            "confidence": "high",
            "category": "Colloquial Phrasing"
        },
        # 2. Spelling Variations / Typos (Conservative)
        {
            "query": "having severe diarhea today",
            "expected_canonical": "diarrhea",
            "confidence": "high", # Now high because "diarhea" is explicitly in synonyms list
            "category": "Typo Correction"
        },
        {
            "query": "having severe diarheea today", # Real typo not in synonym list
            "expected_canonical": "diarrhea",
            "confidence": "moderate", # Moderate because it utilizes conservative SequenceMatcher check
            "category": "Typo Correction"
        },
        # 3. Emergency Phrasing
        {
            "query": "sudden facial drooping",
            "expected_canonical": "facial drooping",
            "confidence": "high",
            "is_emergency": True,
            "category": "Emergency Validation"
        },
        {
            "query": "coughing blood",
            "expected_canonical": "coughing blood",
            "confidence": "high",
            "is_emergency": True,
            "category": "Emergency Validation"
        },
        # 4. Multi-Symptom Normalization
        {
            "query": "my chest feels tight and i am breathing fast",
            "expected_canonicals": ["chest tightness", "rapid breathing"],
            "is_emergency": True,
            "category": "Multi-Symptom Normalization"
        },
        # 5. Ambiguous Symptoms (Conservative Routing)
        {
            "query": "i feel a general weakness",
            "expected_canonical": "weakness",
            "confidence": "low", # Ambiguous keyword weakness resolves with low confidence
            "category": "Ambiguity Management"
        },
        {
            "query": "burning sensation",
            "expected_canonical": "burning",
            "confidence": "low", # Ambiguous keyword burning
            "category": "Ambiguity Management"
        },
        # 6. False Positive Protection (Unrelated / Non-Medical Queries)
        {
            "query": "hello world how are you",
            "expected_canonicals": [],
            "category": "False Positive Prevention"
        },
        {
            "query": "i am feeling fine today",
            "expected_canonicals": [],
            "category": "False Positive Prevention"
        },
        {
            "query": "experiencing a lot of pressure at work lately",
            "expected_canonicals": [], # "pressure" on its own without anatomical qualifier should not aggressively trigger chest pressure
            "category": "False Positive Prevention"
        },
        {
            "query": "burning desire to succeed",
            "expected_canonicals": [], # Metaphorical phrase should not map to painful urination or heartburn
            "category": "False Positive Prevention"
        }
    ]
    
    failed_cases = []
    
    for idx, tc in enumerate(test_cases):
        total_tests += 1
        query = tc["query"]
        category = tc["category"]
        
        result = normalizer.extract_symptoms(query)
        extracted = result["extracted_symptoms"]
        
        passed = False
        
        if "expected_canonicals" in tc:
            # Multi-symptom or empty check
            expected = set(tc["expected_canonicals"])
            actual = set(res["canonical_symptom"] for res in extracted)
            passed = (expected == actual)
            match_desc = f"Expected: {tc['expected_canonicals']}, Actual: {list(actual)}"
        else:
            # Single symptom check
            expected = tc["expected_canonical"]
            confidence = tc["confidence"]
            
            # Find the match
            match = next((res for res in extracted if res["canonical_symptom"] == expected), None)
            if match:
                passed = (match["confidence"] == confidence)
                if "is_emergency" in tc:
                    passed = passed and (match["is_emergency"] == tc["is_emergency"])
                match_desc = f"Expected '{expected}' ({confidence}), Actual matched: '{match['canonical_symptom']}' ({match['confidence']})"
            else:
                passed = False
                match_desc = f"Expected '{expected}' ({confidence}), but not found in extraction."
                
        if passed:
            tests_passed += 1
            print(f"[PASS] Case #{idx+1} [{category}]")
            print(f"  Query : \"{query}\"")
            print(f"  Result: {match_desc}\n")
        else:
            failed_cases.append((idx+1, query, category, match_desc, extracted))
            print(f"[FAIL] Case #{idx+1} [{category}]")
            print(f"  Query : \"{query}\"")
            print(f"  Result: {match_desc}")
            print(f"  Dump  : {extracted}\n")
            
    print("--------------------------------------------------------------------------------")
    print(f"TEST RESULTS: {tests_passed} / {total_tests} PASSED")
    print("--------------------------------------------------------------------------------")
    
    if failed_cases:
        print("[FAIL] Test suite failed with errors!")
        sys.exit(1)
    else:
        print("[PASS] ALL SEMANTIC COGNITIVE TESTS PASSED PERFECTLY!")
        sys.exit(0)

if __name__ == '__main__':
    run_test_suite()
