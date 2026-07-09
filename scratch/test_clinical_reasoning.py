#!/usr/bin/env python3
"""
Extensive Clinical Reasoning Test Suite for MEDICOVER

This script runs 9+ diverse multi-symptom clinical scenarios against the upgraded
backend at http://localhost:5000/predict.

Scenarios cover:
1. Cardiac emergency (Chest pain + Sweating + breathlessness)
2. Gynecology (Pelvic pain + irregular periods + PCOS history)
3. Orthopedic joint presentation (Knee pain + joint stiffness + arthritis history)
4. Respiratory context (Runny nose + cough + shortness of breath + asthma history)
5. Neurological emergency (Severe headache + stiff neck + confusion)
6. Dermatological presentation (Itching + skin rash + scabies indicators)
7. Gastroenterology presentation (Abdominal pain + vomiting + fever)
8. Low confidence triage (Vague query)
9. Elderly general medicine (Back pain + mild fever + elderly)

Run:
python scratch/test_clinical_reasoning.py
"""

import requests
import json

API_URL = "http://localhost:5000/predict"

CLINICAL_TEST_CASES = [
    {
        "id": 1,
        "name": "Cardiac Emergency",
        "payload": {
            "symptom": "chest pain",
            "severity": "Very Severe",
            "duration": "Few Hours",
            "frequency": "Constant",
            "age": 62,
            "sex": "Male",
            "medicalHistory": ["High Blood Pressure", "Hypertension"],
            "bodyPart": "Chest",
            "subBodyPart": "Center Chest",
            "feeling": "Pain",
            "additionalNotes": "Shortness of breath and profuse sweating. Tightness in chest radiating to left arm."
        },
        "expected_doctor": "Cardiologist",
        "expected_disease_keywords": ["myocardial", "infarction", "angina", "coronary", "heart"]
    },
    {
        "id": 2,
        "name": "Gynecology Profile",
        "payload": {
            "symptom": "pelvic pain",
            "severity": "Moderate",
            "duration": "Few Weeks",
            "frequency": "Comes and Goes",
            "age": 25,
            "sex": "Female",
            "medicalHistory": ["PCOS", "PCOD"],
            "bodyPart": "Pelvis",
            "subBodyPart": "Pubic Region",
            "feeling": "Pain",
            "additionalNotes": "Irregular menstrual cycles, severe cramps and bloating."
        },
        "expected_doctor": "Gynecologist",
        "expected_disease_keywords": ["pcos", "pcod", "ovary", "polycystic"]
    },
    {
        "id": 3,
        "name": "Orthopedic Musculoskeletal",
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
            "feeling": "Pain",
            "additionalNotes": "Stiffness in the morning, swelling around joint, bone rubbing sensation."
        },
        "expected_doctor": "Orthopedic",
        "expected_disease_keywords": ["arthritis", "osteoarthritis"]
    },
    {
        "id": 4,
        "name": "Respiratory Distress",
        "payload": {
            "symptom": "runny nose",
            "severity": "Moderate",
            "duration": "Few Days",
            "frequency": "Frequently",
            "age": 32,
            "sex": "Male",
            "medicalHistory": ["Asthma"],
            "bodyPart": "Head",
            "subBodyPart": "Nose",
            "feeling": "Congestion",
            "additionalNotes": "Wheezing, shortness of breath, continuous coughing dry cough."
        },
        "expected_doctor": "Pulmonologist",
        "expected_disease_keywords": ["asthma", "rhinitis", "bronchitis", "copd"]
    },
    {
        "id": 5,
        "name": "Neurological Emergency",
        "payload": {
            "symptom": "headache",
            "severity": "Very Severe",
            "duration": "Few Hours",
            "frequency": "Constant",
            "age": 40,
            "sex": "Female",
            "medicalHistory": [],
            "bodyPart": "Head",
            "subBodyPart": "Brain",
            "feeling": "Throbbing",
            "additionalNotes": "Sudden onset of thunderclap headache, stiff neck, and light confusion."
        },
        "expected_doctor": "Neurologist",
        "expected_disease_keywords": ["migraine", "meningitis", "stroke", "headache"]
    },
    {
        "id": 6,
        "name": "Dermatological Outbreak",
        "payload": {
            "symptom": "itching",
            "severity": "Moderate",
            "duration": "Few Days",
            "frequency": "Constant",
            "age": 19,
            "sex": "Male",
            "medicalHistory": [],
            "bodyPart": "Skin",
            "subBodyPart": "Skin",
            "feeling": "Itching",
            "additionalNotes": "Severe itching at night with red spots/skin rash in finger webs."
        },
        "expected_doctor": "Dermatologist",
        "expected_disease_keywords": ["scabies", "urticaria", "rash", "dermatitis", "eczema"]
    },
    {
        "id": 7,
        "name": "Gastroenterology Triage",
        "payload": {
            "symptom": "abdominal pain",
            "severity": "Severe",
            "duration": "1 Day",
            "frequency": "Constant",
            "age": 28,
            "sex": "Male",
            "medicalHistory": [],
            "bodyPart": "Abdomen",
            "subBodyPart": "Stomach",
            "feeling": "Pain",
            "additionalNotes": "Nausea, vomiting, mild fever, sharp pain in lower right abdomen."
        },
        "expected_doctor": "Gastroenterologist",
        "expected_disease_keywords": ["appendicitis", "gastroenteritis", "abdominal"]
    },
    {
        "id": 8,
        "name": "Low Confidence Safety Fallback",
        "payload": {
            "symptom": "tingling sensation",
            "severity": "Mild",
            "duration": "Few Hours",
            "frequency": "Rarely",
            "age": 30,
            "sex": "Male",
            "medicalHistory": [],
            "bodyPart": "General Body",
            "subBodyPart": "",
            "feeling": "Vague discomfort",
            "additionalNotes": "Slight weird feeling in toe for an hour."
        },
        "expected_doctor": "General Physician",
        "expected_disease_keywords": []
    },
    {
        "id": 9,
        "name": "Elderly Back/Spine Medicine",
        "payload": {
            "symptom": "back pain",
            "severity": "Moderate",
            "duration": "Long Term / Chronic",
            "frequency": "Comes and Goes",
            "age": 75,
            "sex": "Female",
            "medicalHistory": ["Osteoporosis"],
            "bodyPart": "Back",
            "subBodyPart": "Spine",
            "feeling": "Ache",
            "additionalNotes": "Chronic lower back ache aggravated by standing."
        },
        "expected_doctor": "Orthopedic",
        "expected_disease_keywords": ["back pain", "arthritis", "spondylitis"]
    }
]

def run_tests():
    print("=" * 70)
    print("RUNNING MEDIC-OVER CLINICAL REASONING ACCURACY SUITE")
    print("=" * 70)

    total = len(CLINICAL_TEST_CASES)
    doctor_hits = 0
    top1_hits = 0
    top3_hits = 0
    dedup_failures = 0

    for tc in CLINICAL_TEST_CASES:
        print(f"\n[TEST CASE {tc['id']}] {tc['name']}")
        print(f"Input Symptoms: {tc['payload']['symptom']}")
        print(f"Input History : {tc['payload']['medicalHistory']}")
        print(f"Notes         : {tc['payload'].get('additionalNotes', 'None')}")

        try:
            r = requests.post(API_URL, json=tc["payload"], timeout=15)
            if r.status_code != 200:
                print(f"[FAIL] HTTP Status {r.status_code}")
                print(r.text)
                continue
            
            res = r.json()
            matches = res.get("matches", [])
            recommended_doctor = res.get("recommendedDoctor", "General Physician")
            doctor_reason = res.get("doctorReason", [])

            # Check Deduplication (Zero duplicate diseases)
            seen_diseases = set()
            has_duplicates = False
            for m in matches:
                d_name = m.get("Possible_Disease") or m.get("Disease")
                if d_name in seen_diseases:
                    has_duplicates = True
                seen_diseases.add(d_name)

            if has_duplicates:
                print("[FAIL] Deduplication check (Duplicate disease names found in top predictions!)")
                dedup_failures += 1
            else:
                print("[PASS] Deduplication check (Zero duplicate diseases)")

            # Check Doctor Routing
            doc_success = tc["expected_doctor"].lower() in recommended_doctor.lower()
            if doc_success:
                print(f"[PASS] Doctor Recommendation: {recommended_doctor}")
                doctor_hits += 1
            else:
                print(f"[FAIL] Doctor Recommendation (Expected: {tc['expected_doctor']}, Got: {recommended_doctor})")
            print(f"   Reason: {doctor_reason}")

            # Check Diseases
            print("Top-3 Possible Diseases:")
            top1_match = False
            top3_match = False

            # For safety fallback case (id 8), there are no expected disease keywords
            if not tc["expected_disease_keywords"]:
                top1_match = True
                top3_match = True

            for i, m in enumerate(matches[:3]):
                d_name = m.get("Possible_Disease") or m.get("Disease") or "Unknown"
                conf = m.get("confidence") or m.get("Confidence") or 0
                reasons = m.get("reasons") or m.get("reason") or []
                print(f"   {i+1}. {d_name} ({conf}%)")
                
                # Check keywords
                d_name_lower = d_name.lower()
                kw_match = any(kw.lower() in d_name_lower for kw in tc["expected_disease_keywords"])
                if kw_match:
                    top3_match = True
                    if i == 0:
                        top1_match = True

            if top1_match:
                top1_hits += 1
                print("[PASS] Top-1 Disease Match")
            else:
                print("[FAIL] Top-1 Disease Match")

            if top3_match:
                top3_hits += 1
                print("[PASS] Top-3 Disease Match")
            else:
                print("[FAIL] Top-3 Disease Match")

        except Exception as e:
            print(f"[ERROR] Network/Test Error: {e}")

    print("\n" + "=" * 70)
    print("FINAL CLINICAL REASONING EVALUATION SUMMARY")
    print("=" * 70)
    print(f"Doctor Recommendation Accuracy: {(doctor_hits / total) * 100:.2f}% ({doctor_hits}/{total})")
    print(f"Top-1 Disease Accuracy         : {(top1_hits / total) * 100:.2f}% ({top1_hits}/{total})")
    print(f"Top-3 Disease Accuracy         : {(top3_hits / total) * 100:.2f}% ({top3_hits}/{total})")
    print(f"Deduplication Failures         : {dedup_failures}")
    print("=" * 70)

if __name__ == "__main__":
    run_tests()
