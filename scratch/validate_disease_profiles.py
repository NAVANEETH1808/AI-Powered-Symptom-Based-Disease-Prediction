import json
import sys

print("================================================================================")
print("RUNNING COMPREHENSIVE CLINICAL DISEASE PROFILE VALIDATION")
print("================================================================================")

errors = []

# 1. Load files
try:
    taxonomy = json.load(open('data/symptoms/symptom_taxonomy.json', 'r', encoding='utf-8'))
    print("[OK] Successfully loaded symptom_taxonomy.json")
except Exception as e:
    print(f"Failed to load symptom_taxonomy.json: {e}")
    sys.exit(1)

try:
    profiles_data = json.load(open('data/diseases/disease_profiles.json', 'r', encoding='utf-8'))
    print("[OK] Successfully loaded disease_profiles.json")
except Exception as e:
    print(f"Failed to load disease_profiles.json: {e}")
    sys.exit(1)

taxonomy_symptoms = set(sym['name'] for sym in taxonomy.get('symptoms', []))
disease_profiles = profiles_data.get('profiles', [])
disease_names = set(p['disease'] for p in disease_profiles)

allowed_emergencies = {"low", "moderate", "high", "critical"}
allowed_durations = {"acute", "chronic", "episodic", "progressive", "recurrent"}
allowed_severities = {"mild", "moderate", "severe"}
allowed_frequencies = {"constant", "intermittent", "occasional", "rare", "recurrent"}

# 2. Run schema & semantic validations
duplicate_checker = set()

for idx, p in enumerate(disease_profiles):
    name = p.get('disease')
    if not name:
        errors.append(f"Profile at index {idx} is missing 'disease' name.")
        continue
        
    if name in duplicate_checker:
        errors.append(f"Duplicate disease profile found: '{name}'")
    else:
        duplicate_checker.add(name)
        
    # Standard values checks
    em_level = p.get('emergency_level')
    if em_level not in allowed_emergencies:
        errors.append(f"Disease '{name}' has invalid emergency_level: '{em_level}' (Expected one of {allowed_emergencies})")
        
    duration = p.get('typical_duration')
    if duration not in allowed_durations:
        errors.append(f"Disease '{name}' has invalid typical_duration: '{duration}' (Expected one of {allowed_durations})")
        
    severity = p.get('severity_pattern')
    if severity not in allowed_severities:
        errors.append(f"Disease '{name}' has invalid severity_pattern: '{severity}' (Expected one of {allowed_severities})")
        
    frequency = p.get('typical_frequency')
    if frequency not in allowed_frequencies:
        errors.append(f"Disease '{name}' has invalid typical_frequency: '{frequency}' (Expected one of {allowed_frequencies})")
        
    # Cross-reference symptoms with taxonomy (Condition 1 & 9)
    for sym in p.get('primary_symptoms', []):
        if sym != sym.lower():
            errors.append(f"Disease '{name}' primary symptom '{sym}' is not lowercase normalized.")
        if sym not in taxonomy_symptoms:
            errors.append(f"Disease '{name}' references non-existent primary symptom '{sym}' in taxonomy.")
            
    for sym in p.get('secondary_symptoms', []):
        if sym != sym.lower():
            errors.append(f"Disease '{name}' secondary symptom '{sym}' is not lowercase normalized.")
        if sym not in taxonomy_symptoms:
            errors.append(f"Disease '{name}' references non-existent secondary symptom '{sym}' in taxonomy.")
            
    # Red flags checks
    for sym in p.get('red_flags', []):
        if sym != sym.lower():
            errors.append(f"Disease '{name}' red flag '{sym}' is not lowercase normalized.")
        if sym not in taxonomy_symptoms:
            errors.append(f"Disease '{name}' references non-existent red flag '{sym}' in taxonomy.")
            
    # Differential Diagnosis check (Condition 8)
    similar = p.get('similar_conditions', [])
    for sc in similar:
        if sc not in disease_names:
            print(f"  Note: Disease '{name}' similar condition '{sc}' is not defined as a profile in this file.")

# 3. Print validation report
if errors:
    print(f"\n[FAIL] Disease profiles validation failed with {len(errors)} errors:")
    for err in errors:
        print(f"  - {err}")
    sys.exit(1)
else:
    print("\n[PASS] ALL DISEASE PROFILE CROSS-FILE INTEGRITY CHECKS PASSED PERFECTLY!")
    print(f"  - Total Disease Profiles Validated: {len(disease_profiles)}")
    sys.exit(0)
