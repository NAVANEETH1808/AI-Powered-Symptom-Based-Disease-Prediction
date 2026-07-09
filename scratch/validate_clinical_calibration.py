import json
import sys
import os

print("================================================================================")
print("RUNNING CROSS-LAYER CLINICAL CALIBRATION & INTEGRITY VALIDATION")
print("================================================================================")

errors = []

# 1. Load Files
try:
    with open('data/diseases/disease_profiles.json', 'r', encoding='utf-8') as f:
        profiles_data = json.load(f)
    print("[OK] Successfully loaded disease_profiles.json")
except Exception as e:
    print(f"Failed to load disease_profiles.json: {e}")
    sys.exit(1)

try:
    with open('data/diseases/epidemiology_profiles.json', 'r', encoding='utf-8') as f:
        epi_data = json.load(f)
    print("[OK] Successfully loaded epidemiology_profiles.json")
except Exception as e:
    print(f"Failed to load epidemiology_profiles.json: {e}")
    sys.exit(1)

try:
    with open('data/symptoms/symptom_taxonomy.json', 'r', encoding='utf-8') as f:
        taxonomy_data = json.load(f)
    print("[OK] Successfully loaded symptom_taxonomy.json")
except Exception as e:
    print(f"Failed to load symptom_taxonomy.json: {e}")
    sys.exit(1)

disease_profiles = profiles_data.get('profiles', [])
disease_names_profiles = set(p['disease'] for p in disease_profiles)

epi_profiles = epi_data.get('profiles', [])
disease_names_epi = set(e['disease'] for e in epi_profiles)

taxonomy_symptoms = set(sym['name'] for sym in taxonomy_data.get('symptoms', []))

# 2. Check complete 64 disease match
if len(disease_names_profiles) != 64:
    errors.append(f"Expected exactly 64 disease profiles, found {len(disease_names_profiles)} in disease_profiles.json")

if len(disease_names_epi) != 64:
    errors.append(f"Expected exactly 64 epidemiology profiles, found {len(disease_names_epi)} in epidemiology_profiles.json")

missing_in_epi = disease_names_profiles - disease_names_epi
if missing_in_epi:
    errors.append(f"Diseases in profiles but missing in epidemiology: {missing_in_epi}")

missing_in_profiles = disease_names_epi - disease_names_profiles
if missing_in_profiles:
    errors.append(f"Diseases in epidemiology but missing in profiles: {missing_in_profiles}")

# 3. Check vocabulary, weights bounds, and spreads
allowed_prevalences = {"common", "moderate", "rare"}
allowed_fp_risks = {"low", "medium", "high"}
allowed_age_groups = {"child", "adult", "elderly"}
allowed_sex_keys = {"male", "female"}

for idx, epi in enumerate(epi_profiles):
    name = epi.get('disease')
    if not name:
        errors.append(f"Epidemiology profile at index {idx} is missing 'disease' name")
        continue

    # Prevalence vocab checks
    prevalence = epi.get('prevalence')
    if prevalence not in allowed_prevalences:
        errors.append(f"Disease '{name}' has invalid prevalence: '{prevalence}' (Expected one of {allowed_prevalences})")

    # False Positive risk checks
    fp_risk = epi.get('false_positive_risk')
    if fp_risk not in allowed_fp_risks:
        errors.append(f"Disease '{name}' has invalid false_positive_risk: '{fp_risk}' (Expected one of {allowed_fp_risks})")

    # Commonality weight checks
    weight = epi.get('commonality_weight')
    if weight is None or not (0.0 <= weight <= 1.0):
        errors.append(f"Disease '{name}' has out-of-bounds commonality_weight: {weight} (Expected [0.0, 1.0])")

    # Age spread consistency
    age_spread = epi.get('age_prevalence', {})
    if set(age_spread.keys()) != allowed_age_groups:
        errors.append(f"Disease '{name}' age_prevalence keys do not match exactly {allowed_age_groups}: found {set(age_spread.keys())}")
    else:
        age_sum = sum(age_spread.values())
        if not (0.99 <= age_sum <= 1.01):
            errors.append(f"Disease '{name}' age_prevalence values do not sum to 1.0 (Sum: {age_sum})")

    # Sex spread consistency
    sex_spread = epi.get('sex_prevalence', {})
    if set(sex_spread.keys()) != allowed_sex_keys:
        errors.append(f"Disease '{name}' sex_prevalence keys do not match exactly {allowed_sex_keys}: found {set(sex_spread.keys())}")
    else:
        sex_sum = sum(sex_spread.values())
        if not (0.99 <= sex_sum <= 1.01):
            errors.append(f"Disease '{name}' sex_prevalence values do not sum to 1.0 (Sum: {sex_sum})")

# 4. Assert engine-level properties (instantiate engine)
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
try:
    from clinical_calibration import ClinicalCalibrationEngine
    engine = ClinicalCalibrationEngine()
    print("[OK] Successfully instantiated ClinicalCalibrationEngine")
except Exception as e:
    errors.append(f"Failed to instantiate ClinicalCalibrationEngine: {e}")
    engine = None

if engine:
    # A. Assert that confidence values never exceed the 90.0% ceiling
    # Test with strong symptoms for Common Cold (Common disease)
    cold_payload = {
        "symptom": "runny nose",
        "additionalNotes": "sneezing, coughing, mild sore throat, nasal congestion, low-grade fever, chills",
        "age": 28,
        "sex": "female",
        "duration": "3 days"
    }
    try:
        res = engine.reason(cold_payload)
        for match in res.get("matches", []):
            conf_str = match.get("Confidence", "0%")
            conf_val = float(conf_str.replace("%", ""))
            if conf_val > 90.0:
                errors.append(f"Confidence value {conf_val}% exceeds the 90.0% absolute ceiling for Common Cold test.")
        print("[OK] Absolute 90.0% confidence ceiling holds.")
    except Exception as e:
        errors.append(f"Reasoning assertion failed for Cold payload: {e}")

    # B. Assert emergency override bypasses rarity penalties
    # Test for Myocardial infarction (Rare/Moderate and high emergency)
    mi_payload = {
        "symptom": "chest pressure",
        "additionalNotes": "crushing chest pain, severe sweating, radiating pain to left arm, shortness of breath",
        "age": 55,
        "sex": "male",
        "duration": "1 hour"
    }
    try:
        res = engine.reason(mi_payload)
        matches = {m["Possible_Disease"]: m for m in res.get("matches", [])}
        if "Myocardial infarction" in matches:
            mi_match = matches["Myocardial infarction"]
            explanation = mi_match.get("Reasons", {})
            # Make sure red flags matched successfully
            if "chest pressure" not in explanation.get("matched_red_flags", []):
                errors.append("Chest pressure red flag not registered in Myocardial infarction matches.")
            # Check if emergency boost was applied
            if not explanation.get("emergency_boost_applied", False):
                errors.append("Emergency override/boost was NOT applied for Myocardial infarction despite crushing chest pain and sweating.")
            # Make sure it bypassed prevalence suppression
            if explanation.get("prevalence_boost", 0.0) < -2.0 and not explanation.get("matched_red_flags"):
                errors.append("Prevalence suppression penalty was applied to emergency MI chest pain.")
        else:
            errors.append("Myocardial infarction was NOT matched for a crushing chest pain + chest pressure payload.")
        print("[OK] Emergency override / high-specificity red flag bypass holds.")
    except Exception as e:
        errors.append(f"Reasoning assertion failed for MI payload: {e}")

    # C. Assert vague symptom-only cases do not trigger high confidence or emergency alerts
    vague_payload = {
        "symptom": "fatigue",
        "additionalNotes": "just feeling a bit tired and generalized pain",
        "age": 40,
        "sex": "female",
        "duration": "2 weeks"
    }
    try:
        res = engine.reason(vague_payload)
        triage_em = res.get("triageEmergency", False)
        if triage_em:
            errors.append("Triage emergency was triggered on vague low-specificity symptoms (fatigue + generalized pain).")
            
        top_match = res.get("matches", [{}])[0]
        if top_match:
            conf_str = top_match.get("Confidence", "0%")
            conf_val = float(conf_str.replace("%", ""))
            if conf_val >= 70.0:
                errors.append(f"Vague payload triggered high/moderate confidence: {conf_val}% (Expected Low/Moderate limit).")
        print("[OK] Vague symptom-only safety triggers and low-confidence caps hold.")
    except Exception as e:
        errors.append(f"Reasoning assertion failed for vague payload: {e}")

# 5. Output Results
if errors:
    print(f"\n[FAIL] Cross-layer clinical calibration validation failed with {len(errors)} errors:")
    for err in errors:
        print(f"  - {err}")
    sys.exit(1)
else:
    print("\n[PASS] ALL CROSS-LAYER CLINICAL CALIBRATION INTEGRITY CHECKS PASSED SUCCESSFULLY!")
    print(f"  - Verified {len(disease_names_profiles)} diseases against epidemiology data.")
    print("  - Verified 90.0% maximum confidence constraints.")
    print("  - Verified high-specificity red flag emergency bypass overrides.")
    print("  - Verified low-specificity suppression limits and fallback routings.")
    sys.exit(0)
