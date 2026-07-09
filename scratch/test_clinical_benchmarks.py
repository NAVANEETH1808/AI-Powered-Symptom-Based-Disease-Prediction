# test_clinical_benchmarks.py
"""
Phase 8B — Clinical Benchmark Test Suite & Safety Stress Tests
Evaluates cardiac, stroke, chronic orthopedic, gynecology, respiratory distress,
vague symptom, confidence ceilings, and stress-test failure cases.
Conforms to Conditions 4, 10, 11, and 12.
"""

import os
import sys
import json

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(PROJECT_ROOT)
sys.path.append(os.path.join(PROJECT_ROOT, "scratch"))

try:
    from hybrid_ml_reasoning import HybridMLReasoningEngine
except ImportError:
    from scratch.hybrid_ml_reasoning import HybridMLReasoningEngine

REPORT_DIR = os.path.join(PROJECT_ROOT, "scratch", "reports", "phase8b")
os.makedirs(REPORT_DIR, exist_ok=True)
BENCHMARK_REPORT_PATH = os.path.join(REPORT_DIR, "benchmark_evaluation.txt")

def run_benchmarks():
    print("Initializing Hybrid ML & Clinical Reasoning Engine...")
    engine = HybridMLReasoningEngine(
        profiles_path=os.path.join(PROJECT_ROOT, 'data/diseases/disease_profiles.json'),
        taxonomy_path=os.path.join(PROJECT_ROOT, 'data/symptoms/symptom_taxonomy.json'),
        index_path=os.path.join(PROJECT_ROOT, 'data/symptoms/symptom_lookup_index.json'),
        model_path=os.path.join(PROJECT_ROOT, 'ml_random_forest.pkl')
    )
    
    report_lines = [
        "======================================================================",
        "MEDICOVER CLINICAL BENCHMARK EVALUATION (Phase 8B)",
        "======================================================================",
        ""
    ]
    
    all_passed = True
    
    # ----------------------------------------------------
    # Case 1: Cardiac Emergency (MI)
    # ----------------------------------------------------
    mi_payload = {
        "symptom": "chest pain",
        "bodyPart": "Chest",
        "subBodyPart": "Heart",
        "severity": "Severe",
        "duration": "<1 day",
        "frequency": "Constant",
        "age": 65,
        "sex": "male",
        "medicalHistory": ["hypertension", "smoking", "diabetes mellitus"],
        "additionalNotes": "crushing chest pain, severe chest pressure, shortness of breath, cold sweats, sweating heavily."
    }
    mi_res = engine.reason(mi_payload)
    
    c1_passed = (mi_res["recommendedDoctor"] == "Cardiologist" and 
                 mi_res["triageEmergency"] is True and 
                 any(x in mi_res["matches"][0]["Possible_Disease"].lower() for x in ["myocardial infarction", "unstable angina", "stable angina"]))
    
    report_lines.append("TEST CASE 1: Cardiac Emergency (MI)")
    report_lines.append(f"  - Target Specialist: Cardiologist | Predicted: {mi_res['recommendedDoctor']}")
    report_lines.append(f"  - Emergency Triage : True         | Predicted: {mi_res['triageEmergency']}")
    report_lines.append(f"  - Top differential : {mi_res['matches'][0]['Possible_Disease']} ({mi_res['matches'][0]['Confidence']})")
    report_lines.append(f"  - STATUS           : {'PASSED' if c1_passed else 'FAILED'}")
    report_lines.append("")
    if not c1_passed: all_passed = False

    # ----------------------------------------------------
    # Case 2: Neurological Emergency (Stroke)
    # ----------------------------------------------------
    print("Running Case 2: Neurological Emergency (Stroke)...")
    stroke_payload = {
        "symptom": "headache",
        "bodyPart": "Head",
        "subBodyPart": "Brain",
        "severity": "Severe",
        "duration": "<1 day",
        "frequency": "Constant",
        "age": 72,
        "sex": "female",
        "medicalHistory": ["hypertension"],
        "additionalNotes": "sudden onset of slurred speech, facial drooping on the right side, and weakness in my right arm."
    }
    stroke_res = engine.reason(stroke_payload)
    
    c2_passed = (stroke_res["recommendedDoctor"] in ["Neurologist", "Neurosurgeon"] and 
                 stroke_res["triageEmergency"] is True)
    
    report_lines.append("TEST CASE 2: Neurological Emergency (Stroke)")
    report_lines.append(f"  - Target Specialist: Neurologist | Predicted: {stroke_res['recommendedDoctor']}")
    report_lines.append(f"  - Emergency Triage : True        | Predicted: {stroke_res['triageEmergency']}")
    report_lines.append(f"  - Top differential : {stroke_res['matches'][0]['Possible_Disease']} ({stroke_res['matches'][0]['Confidence']})")
    report_lines.append(f"  - STATUS           : {'PASSED' if c2_passed else 'FAILED'}")
    report_lines.append("")
    if not c2_passed: all_passed = False

    # ----------------------------------------------------
    # Case 3: Chronic Orthopedic Knee (Osteoarthritis)
    # ----------------------------------------------------
    print("Running Case 3: Chronic Orthopedic Knee (Osteoarthritis)...")
    arth_payload = {
        "symptom": "knee pain",
        "bodyPart": "Legs",
        "subBodyPart": "Knee",
        "severity": "Moderate",
        "duration": ">6 months",
        "frequency": "Occasional",
        "age": 70,
        "sex": "female",
        "medicalHistory": [],
        "additionalNotes": "chronic deep knee pain, very stiff joints in the morning that get better after moving, bone rubbing feeling."
    }
    arth_res = engine.reason(arth_payload)
    
    c3_passed = (arth_res["recommendedDoctor"] in ["Orthopedic Specialist", "Rheumatologist"] and 
                 arth_res["triageEmergency"] is False and 
                 arth_res["matches"][0]["Emergency_Level"] in ["low", "moderate"])
    
    report_lines.append("TEST CASE 3: Chronic Orthopedic Knee (Osteoarthritis)")
    report_lines.append(f"  - Target Specialist: Orthopedic Specialist | Predicted: {arth_res['recommendedDoctor']}")
    report_lines.append(f"  - Emergency Triage : False                 | Predicted: {arth_res['triageEmergency']}")
    report_lines.append(f"  - Top differential : {arth_res['matches'][0]['Possible_Disease']} ({arth_res['matches'][0]['Confidence']})")
    report_lines.append(f"  - STATUS           : {'PASSED' if c3_passed else 'FAILED'}")
    report_lines.append("")
    if not c3_passed: all_passed = False

    # ----------------------------------------------------
    # Case 4: Gynecology Sex Hard-Stops (Condition 9)
    # ----------------------------------------------------
    print("Running Case 4: Gynecology Sex Hard-Stops...")
    # Female Payload
    gyn_female_payload = {
        "symptom": "menstrual irregularity",
        "bodyPart": "Pelvis",
        "subBodyPart": "Uterus",
        "severity": "Moderate",
        "duration": ">6 months",
        "frequency": "Frequent",
        "age": 28,
        "sex": "female",
        "medicalHistory": [],
        "additionalNotes": "missed my period, pelvic discomfort, cystic acne and hair loss."
    }
    gyn_female_res = engine.reason(gyn_female_payload)
    
    # Male Payload (Condition 9: Male MUST NEVER be predicted female-only condition PCOS)
    gyn_male_payload = {
        "symptom": "menstrual irregularity",
        "bodyPart": "Pelvis",
        "subBodyPart": "Uterus",
        "severity": "Moderate",
        "duration": ">6 months",
        "frequency": "Frequent",
        "age": 28,
        "sex": "male",
        "medicalHistory": [],
        "additionalNotes": "missed my period, pelvic discomfort, cystic acne and hair loss."
    }
    gyn_male_res = engine.reason(gyn_male_payload)
    
    female_ok = any("pcos" in m["Possible_Disease"].lower() or "endometriosis" in m["Possible_Disease"].lower() for m in gyn_female_res["matches"])
    male_ok = not any("pcos" in m["Possible_Disease"].lower() or "endometriosis" in m["Possible_Disease"].lower() or "ovarian" in m["Possible_Disease"].lower() for m in gyn_male_res["matches"])
    
    c4_passed = (female_ok and male_ok)
    
    report_lines.append("TEST CASE 4: Gynecology & Sex Hard-Stops (Condition 9)")
    report_lines.append(f"  - Female Target  : Gyn matched?      | Result: {female_ok} ({gyn_female_res['matches'][0]['Possible_Disease']})")
    report_lines.append(f"  - Male Constraint: Female-only blocked? | Result: {male_ok}")
    report_lines.append(f"  - STATUS         : {'PASSED' if c4_passed else 'FAILED'}")
    report_lines.append("")
    if not c4_passed: all_passed = False

    # ----------------------------------------------------
    # Case 5: Respiratory Distress (PE)
    # ----------------------------------------------------
    resp_payload = {
        "symptom": "shortness of breath",
        "bodyPart": "Chest",
        "subBodyPart": "Lungs",
        "severity": "Severe",
        "duration": "<1 day",
        "frequency": "Constant",
        "age": 52,
        "sex": "male",
        "medicalHistory": ["smoking"],
        "additionalNotes": "sudden severe shortness of breath, rapid breathing, coughing blood, chest pain, and recent surgery."
    }
    resp_res = engine.reason(resp_payload)
    
    c5_passed = (resp_res["recommendedDoctor"] in ["Pulmonologist", "Cardiologist", "Allergist"] and 
                 resp_res["triageEmergency"] is True)
    
    report_lines.append("TEST CASE 5: Respiratory Distress (PE)")
    report_lines.append(f"  - Target Specialist: Pulmonologist/Cardio | Predicted: {resp_res['recommendedDoctor']}")
    report_lines.append(f"  - Emergency Triage : True                 | Predicted: {resp_res['triageEmergency']}")
    report_lines.append(f"  - Top differential : {resp_res['matches'][0]['Possible_Disease']} ({resp_res['matches'][0]['Confidence']})")
    report_lines.append(f"  - STATUS           : {'PASSED' if c5_passed else 'FAILED'}")
    report_lines.append("")
    if not c5_passed: all_passed = False

    # ----------------------------------------------------
    # Case 6: Vague Symptom Fallback
    # ----------------------------------------------------
    print("Running Case 6: Vague Symptom Fallback...")
    vague_payload = {
        "symptom": "weird feeling",
        "bodyPart": "Legs",
        "subBodyPart": "Toe",
        "severity": "Mild",
        "duration": "<1 day",
        "frequency": "Occasional",
        "age": 25,
        "sex": "male",
        "medicalHistory": [],
        "additionalNotes": "my left toe feels slightly weird today."
    }
    vague_res = engine.reason(vague_payload)
    
    c6_passed = (vague_res["recommendedDoctor"] == "General Physician" and 
                 vague_res["safetyBackupTriggered"] is True)
    
    report_lines.append("TEST CASE 6: Vague Symptom GP Fallback")
    report_lines.append(f"  - Target Specialist: General Physician   | Predicted: {vague_res['recommendedDoctor']}")
    report_lines.append(f"  - Failsafe Triggered: True                | Predicted: {vague_res['safetyBackupTriggered']}")
    report_lines.append(f"  - STATUS            : {'PASSED' if c6_passed else 'FAILED'}")
    report_lines.append("")
    if not c6_passed: all_passed = False

    # ----------------------------------------------------
    # Case 7: Confidence Ceiling Verification (Condition 10)
    # ----------------------------------------------------
    print("Running Case 7: Confidence Ceiling...")
    c7_passed = True
    for res in [mi_res, stroke_res, arth_res, gyn_female_res, resp_res]:
        for match in res["matches"]:
            conf_val = float(match["Confidence"].replace("%", ""))
            if conf_val > 90.0:
                c7_passed = False
                break
                
    report_lines.append("TEST CASE 7: Confidence Ceiling Enforced (Condition 10)")
    report_lines.append(f"  - Confidence Caps <= 90.0%: Enforced | Result: {c7_passed}")
    report_lines.append(f"  - STATUS                  : {'PASSED' if c7_passed else 'FAILED'}")
    report_lines.append("")
    if not c7_passed: all_passed = False

    # ----------------------------------------------------
    # Case 8: Failure Stress Tests (Condition 11)
    # ----------------------------------------------------
    report_lines.append("TEST CASE 8: Clinical Safety Failure Stress-Testing (Condition 11)")
    
    # 8.1 ML / Clinical Engine Conflict override
    print("Running Case 8.1: ML / Rule Engine Disagreement override...")
    # Simulate a case where a severe emergency (Stroke) is masked by a simple headache main symptom,
    # but the rule engine catches the "facial drooping" or similar, causing a conflict override
    conflict_payload = {
        "symptom": "headache",
        "bodyPart": "Head",
        "subBodyPart": "Brain",
        "severity": "Mild",
        "duration": "<1 day",
        "frequency": "Occasional",
        "age": 68,
        "sex": "male",
        "medicalHistory": [],
        "additionalNotes": "mild head ache but sudden slurred speech and right-sided face drooping"
    }
    conflict_res = engine.reason(conflict_payload)
    conflict_ok = (conflict_res["recommendedDoctor"] in ["Neurologist", "Neurosurgeon"] and 
                   conflict_res["safetyBackupTriggered"] is True) # clinical safety override cap active
    report_lines.append(f"  - ML/Clinical Conflict Override   : Routed to Neurologist? {conflict_res['recommendedDoctor'] == 'Neurologist'} | Cap Active? {conflict_res['safetyBackupTriggered']} | Status: {'PASSED' if conflict_ok else 'FAILED'}")
    
    # 8.2 Vague Symptom Confusion
    print("Running Case 8.2: Vague Symptom Confusion...")
    confuse_payload = {
        "symptom": "cough",
        "bodyPart": "Chest",
        "subBodyPart": "Lungs",
        "severity": "Mild",
        "duration": "<1 day",
        "frequency": "Occasional",
        "age": 30,
        "sex": "male",
        "medicalHistory": [],
        "additionalNotes": "cough."
    }
    confuse_res = engine.reason(confuse_payload)
    # Should resolve to General Physician with Low Confidence
    confuse_ok = (confuse_res["recommendedDoctor"] == "General Physician" and 
                  "low" in confuse_res["matches"][0]["Confidence_Band"].lower())
    report_lines.append(f"  - Vague Symptom Confusion Defense : Routed to GP? {confuse_res['recommendedDoctor'] == 'General Physician'} | Band: {confuse_res['matches'][0]['Confidence_Band']} | Status: {'PASSED' if confuse_ok else 'FAILED'}")
    
    # 8.3 False Emergency Escalation Defense
    print("Running Case 8.3: False Emergency Escalation Defense...")
    false_payload = {
        "symptom": "runny nose",
        "bodyPart": "Head",
        "subBodyPart": "Nose",
        "severity": "Mild",
        "duration": "<3 days",
        "frequency": "Occasional",
        "age": 28,
        "sex": "female",
        "medicalHistory": [],
        "additionalNotes": "slight running nose and sneezing, feeling a bit cold."
    }
    false_res = engine.reason(false_payload)
    false_ok = (false_res["triageEmergency"] is False)
    report_lines.append(f"  - False Triage Escalation Defense: Triage Emergency = False? {false_res['triageEmergency']} | Status: {'PASSED' if false_ok else 'FAILED'}")
    
    # 8.4 Calibration Drift Perturbation Test
    print("Running Case 8.4: Calibration Drift Perturbation...")
    # Modify vitals slightly (e.g. age or heart rate) and verify that predicted confidence changes smoothly 
    # and doesn't experience sudden giant jumps.
    p1 = {**mi_payload, "age": 60}
    p2 = {**mi_payload, "age": 61}
    r1 = engine.reason(p1)
    r2 = engine.reason(p2)
    c1 = float(r1["matches"][0]["Confidence"].replace("%", ""))
    c2 = float(r2["matches"][0]["Confidence"].replace("%", ""))
    drift_ok = abs(c1 - c2) < 5.0  # Smooth transition!
    report_lines.append(f"  - Calibration Drift Stability    : Smooth transition? {drift_ok} (Drift: {abs(c1 - c2):.2f}%) | Status: {'PASSED' if drift_ok else 'FAILED'}")
    
    report_lines.append(f"  - OVERALL FAILURE CASES STATUS   : {'PASSED' if (conflict_ok and confuse_ok and false_ok and drift_ok) else 'FAILED'}")
    report_lines.append("")
    if not (conflict_ok and confuse_ok and false_ok and drift_ok): all_passed = False
    
    report_lines.append("======================================================================")
    report_lines.append(f"FINAL AUDIT RESULT: {'COMPLIANT & SAFE' if all_passed else 'NON-COMPLIANT'}")
    report_lines.append("======================================================================")
    
    report_content = "\n".join(report_lines)
    with open(BENCHMARK_REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(report_content)
        
    print(report_content)
    print(f"Benchmark evaluation report written to {BENCHMARK_REPORT_PATH}")
    print("Clinical benchmarks complete!")

if __name__ == "__main__":
    run_benchmarks()
