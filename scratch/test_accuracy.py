#!/usr/bin/env python3
"""
REAL API-based accuracy testing suite for MEDICOVER

This script tests the ACTUAL Flask backend endpoint:
http://localhost:5000/predict

It evaluates:
- Disease prediction accuracy
- Doctor recommendation accuracy
- Confidence scores
- API stability
- Real backend responses

Run:
python scratch/test_accuracy.py
"""

import requests
import json
from typing import List, Dict, Any

API_URL = "http://localhost:5000/predict"

# ============================================================
# TEST CASES
# ============================================================

TEST_CASES = [
    {
        "id": 1,
        "payload": {
            "symptom": "knee pain",
            "severity": "Severe",
            "duration": "Long Term / Chronic",
            "frequency": "Constant",
            "age": 58,
            "sex": "Female",
            "medicalHistory": ["Arthritis"],
            "bodyPart": "Legs",
            "subBodyPart": "Knee",
            "feeling": "Pain"
        },
        "expected_doctor": "Orthopedic",
        "expected_disease_keywords": [
            "arthritis",
            "osteoarthritis"
        ]
    },

    {
        "id": 2,
        "payload": {
            "symptom": "pelvic pain",
            "severity": "Moderate",
            "duration": "Few Weeks",
            "frequency": "Comes and Goes",
            "age": 24,
            "sex": "Female",
            "medicalHistory": ["PCOD/PCOS"],
            "bodyPart": "Pelvis",
            "subBodyPart": "Pubic Region",
            "feeling": "Pain",
            "additionalNotes": "Irregular periods and bloating"
        },
        "expected_doctor": "Gynecologist",
        "expected_disease_keywords": [
            "pcos",
            "pcod"
        ]
    },

    {
        "id": 3,
        "payload": {
            "symptom": "chest pain",
            "severity": "Very Severe",
            "duration": "Few Hours",
            "frequency": "Constant",
            "age": 60,
            "sex": "Male",
            "medicalHistory": ["High Blood Pressure"],
            "bodyPart": "Chest",
            "subBodyPart": "Center Chest",
            "feeling": "Pain",
            "additionalNotes": "Shortness of breath and sweating"
        },
        "expected_doctor": "Cardiologist",
        "expected_disease_keywords": [
            "heart",
            "cardiac",
            "angina"
        ]
    }
]

# ============================================================
# HELPERS
# ============================================================

def print_separator():
    print("=" * 60)

def normalize(text):
    if not text:
        return ""
    return str(text).strip().lower()

# ============================================================
# MAIN TEST LOGIC
# ============================================================

doctor_hits = 0
top1_hits = 0
top3_hits = 0

total_cases = len(TEST_CASES)

print_separator()
print("MEDICOVER ACCURACY TEST SUITE")
print_separator()

for case in TEST_CASES:

    print("\n")
    print_separator()
    print(f"TEST CASE #{case['id']}")
    print_separator()

    print("\nINPUT PAYLOAD:")
    print(json.dumps(case["payload"], indent=2))

    try:
        response = requests.post(
            API_URL,
            json=case["payload"],
            timeout=60
        )

        print(f"\nAPI STATUS: {response.status_code}")

        if response.status_code != 200:
            print("❌ API FAILED")
            print(response.text)
            continue

        data = response.json()

        matches = data.get("matches", [])

        recommended_doctor = normalize(
            data.get("recommendedDoctor", "General Physician")
        )

        # ====================================================
        # DISPLAY PREDICTIONS
        # ====================================================

        print("\nTOP PREDICTIONS:")

        top3_match = False
        top1_match = False

        for idx, match in enumerate(matches[:3]):

            disease = (
                match.get("Disease")
                or match.get("disease")
                or "Unknown"
            )

            confidence = (
                match.get("confidence")
                or match.get("Confidence")
                or 0
            )

            reasons = (
                match.get("reason")
                or match.get("Reason")
                or []
            )

            print(f"\n{idx+1}. {disease}")
            print(f"   Confidence: {confidence}%")

            if reasons:
                print("   Reasons:")
                for r in reasons:
                    print(f"   - {r}")

            disease_lower = normalize(disease)

            keyword_match = any(
                kw in disease_lower
                for kw in case["expected_disease_keywords"]
            )

            if idx == 0 and keyword_match:
                top1_match = True

            if keyword_match:
                top3_match = True

        # ====================================================
        # DOCTOR EVALUATION
        # ====================================================

        expected_doctor = normalize(case["expected_doctor"])

        doctor_correct = (
            expected_doctor in recommended_doctor
        )

        # ====================================================
        # PRINT DOCTOR RESULT
        # ====================================================

        print("\nDOCTOR RECOMMENDATION:")
        print(f"Expected: {case['expected_doctor']}")
        print(f"Predicted: {recommended_doctor}")

        print("\nRESULTS:")

        if doctor_correct:
            print("✅ Doctor Recommendation Correct")
            doctor_hits += 1
        else:
            print("❌ Doctor Recommendation Incorrect")

        if top1_match:
            print("✅ Top-1 Disease Match Correct")
            top1_hits += 1
        else:
            print("❌ Top-1 Disease Match Incorrect")

        if top3_match:
            print("✅ Top-3 Disease Match Correct")
            top3_hits += 1
        else:
            print("❌ Top-3 Disease Match Incorrect")

    except Exception as e:
        print(f"\n❌ TEST FAILED: {str(e)}")

# ============================================================
# FINAL SUMMARY
# ============================================================

print("\n")
print_separator()
print("FINAL ACCURACY RESULTS")
print_separator()

doctor_accuracy = (doctor_hits / total_cases) * 100
top1_accuracy = (top1_hits / total_cases) * 100
top3_accuracy = (top3_hits / total_cases) * 100

print(f"\nDoctor Recommendation Accuracy: {doctor_accuracy:.2f}%")
print(f"Top-1 Disease Accuracy: {top1_accuracy:.2f}%")
print(f"Top-3 Disease Accuracy: {top3_accuracy:.2f}%")

print("\n")
print_separator()
print("TESTING COMPLETE")
print_separator()