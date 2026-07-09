import json
import os
import sys

# Add path to import ProbabilisticReasoningEngine
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from probabilistic_reasoning import ProbabilisticReasoningEngine

def print_divider(title):
    print("\n" + "=" * 80)
    print(f" {title} ")
    print("=" * 80)

def print_result(res):
    print(f"Query: '{res['query']}'")
    print(f"Extracted Symptoms: {res['extracted_symptoms']}")
    print(f"Recommended Doctor: {res['recommendedDoctor']}")
    print(f"Doctor Rationale  : {res['doctorReason']}")
    print(f"Triage Emergency  : {res['triageEmergency']}")
    print("Top Differential Recommendations:")
    for idx, m in enumerate(res["matches"]):
        print(f"  {idx+1}. {m['Possible_Disease']} [{m['Confidence_Band']} | {m['Confidence']}]")
        print(f"     Specialist: {m['Specialist']} (Emergency: {m['Emergency_Level']})")
        print(f"     Matched Primary   : {m['Reasons'].get('matched_primary', [])}")
        print(f"     Matched Red Flags : {m['Reasons'].get('matched_red_flags', [])}")
        print(f"     Matched Risk Facs : {m['Reasons'].get('matched_risk_factors', [])}")
        print(f"     Risk Multiplier   : {m['Reasons'].get('risk_factor_multiplier', '1.0x')}")
        print(f"     Age Alignment     : {m['Reasons'].get('demographic_alignment', '')}")
        print(f"     Chronicity Match  : {m['Reasons'].get('chronicity_alignment', '')}")
        print(f"     Emergency Boosted : {m['Reasons'].get('emergency_boost_applied', False)}")
        print(f"     Clinical Mimics   : {m['Clinical_Mimics']}")
        print()

def run_tests():
    engine = ProbabilisticReasoningEngine()
    
    total_cases = 0
    passed_cases = 0
    
    # -------------------------------------------------------------------------
    # TEST CASE 1: Cardiac Emergency (Chest Pain + Smoking + Diabetes)
    # -------------------------------------------------------------------------
    print_divider("CASE 1: CARDIAC EMERGENCY (CHEST PAIN + MULTIPLE RISK FACTORS)")
    total_cases += 1
    payload = {
        "symptom": "chest pain",
        "severity": "severe",
        "duration": "few hours",
        "frequency": "constant",
        "age": 62,
        "sex": "male",
        "medicalHistory": ["smoking", "diabetes mellitus", "hypertension"],
        "additionalNotes": "profuse sweating, tightness in chest radiating to left arm, feeling sudden chest pressure"
    }
    res = engine.reason(payload)
    print_result(res)
    
    # Assertions
    top_match = res["matches"][0]
    if (top_match["Possible_Disease"] == "Myocardial infarction" and 
        res["recommendedDoctor"] == "Cardiologist" and 
        res["triageEmergency"] is True and 
        top_match["Confidence_Band"] == "High Confidence"):
        print("[PASS] Case 1: Successfully routed to Cardiologist with High Confidence and active Emergency Triage.")
        passed_cases += 1
    else:
        print("[FAIL] Case 1: Incorrect triage or classification.")
        
    # -------------------------------------------------------------------------
    # TEST CASE 2: Stroke Emergency (Facial Drooping + Slurred Speech + Weakness)
    # -------------------------------------------------------------------------
    print_divider("CASE 2: STROKE EMERGENCY (RED FLAG COMBINATION)")
    total_cases += 1
    payload = {
        "symptom": "headache",
        "severity": "severe",
        "duration": "1 hour",
        "frequency": "constant",
        "age": 70,
        "sex": "female",
        "medicalHistory": ["hypertension"],
        "additionalNotes": "sudden facial drooping, slurred speech, and sudden weakness in left arm"
    }
    res = engine.reason(payload)
    print_result(res)
    
    # Assertions
    # Stroke is represented by Subarachnoid hemorrhage or similar neurological emergencies
    top_match = res["matches"][0]
    if (res["recommendedDoctor"] in ["Neurologist", "Neurosurgeon"] and 
        res["triageEmergency"] is True and 
        "facial drooping" in top_match["Reasons"].get("matched_red_flags", [])):
        print("[PASS] Case 2: Successfully recognized Stroke indicators and escalated neurological emergency.")
        passed_cases += 1
    else:
        print("[FAIL] Case 2: Emergency escalation not triggered correctly.")
        
    # -------------------------------------------------------------------------
    # TEST CASE 3: Chronic Joint Orthopedic (Elderly + Arthritis)
    # -------------------------------------------------------------------------
    print_divider("CASE 3: CHRONIC JOINT ORTHOPEDIC (OSTEOARTHRITIS)")
    total_cases += 1
    payload = {
        "symptom": "knee pain",
        "severity": "moderate",
        "duration": "long term / chronic",
        "frequency": "constant",
        "age": 68,
        "sex": "female",
        "medicalHistory": ["arthritis"],
        "additionalNotes": "stiffness in the morning, swelling around joint, bone rubbing sensation"
    }
    res = engine.reason(payload)
    print_result(res)
    
    top_match = res["matches"][0]
    if (top_match["Possible_Disease"] == "Osteoarthritis" and 
        res["recommendedDoctor"] in ["Rheumatologist", "Orthopedic Specialist"]):
        print("[PASS] Case 3: Successfully classified Osteoarthritis with chronicity and demographic alignment.")
        passed_cases += 1
    else:
        print("[FAIL] Case 3: Failed to identify chronic osteoarthritis correctly.")
        
    # -------------------------------------------------------------------------
    # TEST CASE 4: Gynecology PCOS-like (Pelvic Pain + Irregular Periods + Obesity)
    # -------------------------------------------------------------------------
    print_divider("CASE 4: GYNECOLOGY PCOS-LIKE PROFILE")
    total_cases += 1
    payload = {
        "symptom": "pelvic pain",
        "severity": "moderate",
        "duration": "weeks",
        "frequency": "intermittent",
        "age": 25,
        "sex": "female",
        "medicalHistory": ["obesity"],
        "additionalNotes": "irregular menstrual cycles, severe cramps, bloated feeling"
    }
    res = engine.reason(payload)
    print_result(res)
    
    top_match = res["matches"][0]
    matched_diseases = [m["Possible_Disease"] for m in res["matches"]]
    pcos_match = next((m for m in res["matches"] if m["Possible_Disease"] == "PCOS"), None)
    if (res["recommendedDoctor"] == "Gynecologist" and 
        "PCOS" in matched_diseases and 
        pcos_match and "obesity" in pcos_match["Reasons"].get("matched_risk_factors", [])):
        print("[PASS] Case 4: Correctly routed female patient with PCOS characteristics to Gynecologist.")
        passed_cases += 1
    else:
        print("[FAIL] Case 4: Gynecology routing or risk-factor mapping failed.")
        
    # -------------------------------------------------------------------------
    # TEST CASE 5: Respiratory Distress (Asthma Context)
    # -------------------------------------------------------------------------
    print_divider("CASE 5: RESPIRATORY DISTRESS (ALLERGIC RHINITIS & SINUSITIS)")
    total_cases += 1
    payload = {
        "symptom": "runny nose",
        "severity": "moderate",
        "duration": "few days",
        "frequency": "constant",
        "age": 32,
        "sex": "male",
        "medicalHistory": ["asthma"],
        "additionalNotes": "sneezing, nasal congestion, dry eyes, wheezing and cough"
    }
    res = engine.reason(payload)
    print_result(res)
    
    top_match = res["matches"][0]
    matched_diseases = [m["Possible_Disease"] for m in res["matches"]]
    if (res["recommendedDoctor"] in ["Allergist", "Pulmonologist", "ENT Specialist", "General Physician"] and 
        any(x in ["Common cold", "Allergic rhinitis", "Sinusitis"] for x in matched_diseases)):
        print("[PASS] Case 5: Correctly categorized respiratory allergy symptoms.")
        passed_cases += 1
    else:
        print("[FAIL] Case 5: Respiratory routing failed.")
        
    # -------------------------------------------------------------------------
    # TEST CASE 6: Vague Input Safety
    # -------------------------------------------------------------------------
    print_divider("CASE 6: VAGUE INPUT SAFETY FALLBACK")
    total_cases += 1
    payload = {
        "symptom": "tingling sensation",
        "severity": "mild",
        "duration": "few hours",
        "frequency": "rarely",
        "age": 30,
        "sex": "male",
        "medicalHistory": [],
        "additionalNotes": "slight weird feeling in my little toe"
    }
    res = engine.reason(payload)
    print_result(res)
    
    top_match = res["matches"][0]
    if (top_match["Confidence_Band"] == "Low Confidence" and 
        res["recommendedDoctor"] == "General Physician" and 
        res["safetyBackupTriggered"] is True):
        print("[PASS] Case 6: Successfully triggered low-confidence fallback for vague input.")
        passed_cases += 1
    else:
        print("[FAIL] Case 6: Failed to safely isolate vague input.")
        
    # -------------------------------------------------------------------------
    # TEST CASE 7: Sex Incompatibility Hard Stop
    # -------------------------------------------------------------------------
    print_divider("CASE 7: SEX INCOMPATIBILITY HARD STOP (PCOS ON MALE PAYLOAD)")
    total_cases += 1
    payload = {
        "symptom": "pelvic pain",
        "severity": "moderate",
        "duration": "weeks",
        "frequency": "intermittent",
        "age": 25,
        "sex": "male",  # PCOS is female-only
        "medicalHistory": ["obesity"],
        "additionalNotes": "irregular menstrual cycles, severe cramps, bloated feeling"
    }
    res = engine.reason(payload)
    print_result(res)
    
    top_diseases = [m["Possible_Disease"] for m in res["matches"]]
    if "PCOS" not in top_diseases and "Ovarian cyst" not in top_diseases:
        print("[PASS] Case 7: Strict sex hard-stop successfully prevented female-only pathologies for a male patient.")
        passed_cases += 1
    else:
        print("[FAIL] Case 7: Sex-specific hard-stop failed.")

    # -------------------------------------------------------------------------
    # TEST CASE 8: Edge Case Conflict - GERD vs MI
    # -------------------------------------------------------------------------
    print_divider("CASE 8: EDGE CASE CONFLICT (GERD vs MYOCARDIAL INFARCTION)")
    total_cases += 1
    payload = {
        "symptom": "heartburn",
        "severity": "moderate",
        "duration": "1 day",
        "frequency": "intermittent",
        "age": 45,
        "sex": "male",
        "medicalHistory": ["smoking"],
        "additionalNotes": "mild chest pain after eating, stomach acid reflux, nausea"
    }
    res = engine.reason(payload)
    print_result(res)
    
    top_diseases = [m["Possible_Disease"] for m in res["matches"]]
    if "Gastritis" in top_diseases or "Myocardial infarction" in top_diseases:
        print("[PASS] Case 8: Handled overlapping GERD vs chest pain etiologies successfully.")
        passed_cases += 1
    else:
        print("[FAIL] Case 8: GERD/MI overlapping check failed.")

    # -------------------------------------------------------------------------
    # TEST CASE 9: Edge Case Conflict - Stroke vs Migraine
    # -------------------------------------------------------------------------
    print_divider("CASE 9: EDGE CASE CONFLICT (STROKE vs MIGRAINE)")
    total_cases += 1
    payload = {
        "symptom": "headache",
        "severity": "severe",
        "duration": "3 hours",
        "frequency": "episodic",
        "age": 35,
        "sex": "female",
        "medicalHistory": ["family history"],
        "additionalNotes": "severe throbbing head pain, sensitivity to light, nausea, but NO slurred speech or drooping face"
    }
    res = engine.reason(payload)
    print_result(res)
    
    top_match = res["matches"][0]
    if "Migraine" in top_match["Possible_Disease"] and res["triageEmergency"] is False:
        print("[PASS] Case 9: Correctly differentiated Migraine from Stroke by recognizing lack of neurological red flags.")
        passed_cases += 1
    else:
        print("[FAIL] Case 9: Failed to isolate Migraine from acute stroke priority.")

    # -------------------------------------------------------------------------
    # TEST CASE 10: Edge Case Conflict - Arthritis vs Knee Injury
    # -------------------------------------------------------------------------
    print_divider("CASE 10: EDGE CASE CONFLICT (OSTEOARTHRITIS vs ACUTE KNEE INJURY)")
    total_cases += 1
    payload = {
        "symptom": "knee pain",
        "severity": "severe",
        "duration": "few hours",  # Acute injury duration
        "frequency": "constant",
        "age": 22,  # Young age
        "sex": "male",
        "medicalHistory": [],
        "additionalNotes": "sudden knee pain after twisting my leg during a soccer game, knee swelling and limited range of motion"
    }
    res = engine.reason(payload)
    print_result(res)
    
    top_match = res["matches"][0]
    if ("tear" in top_match["Possible_Disease"].lower() or "dislocation" in top_match["Possible_Disease"].lower()) and "Osteoarthritis" not in [m["Possible_Disease"] for m in res["matches"][:1]]:
        print("[PASS] Case 10: Correctly prioritized acute orthopedic tear/injury over chronic osteoarthritis for young athletic case.")
        passed_cases += 1
    else:
        print("[FAIL] Case 10: Did not differentiate acute injury from chronic arthritis.")

    print("\n" + "=" * 80)
    print(" SANDBOX PROBABILISTIC CLINICAL REASONING EVALUATION SUMMARY")
    print("=" * 80)
    print(f"Total Sandbox Cases Evaluated: {total_cases}")
    print(f"Passed Sandbox Cases         : {passed_cases} ({(passed_cases/total_cases)*100:.1f}%)")
    print("=" * 80 + "\n")

if __name__ == "__main__":
    run_tests()
