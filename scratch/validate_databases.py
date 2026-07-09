import json
import sys

print("================================================================================")
print("RUNNING COMPREHENSIVE CLINICAL KNOWLEDGE BASE INTEGRITY VALIDATION")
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
    synonyms = json.load(open('data/synonyms/symptom_synonyms.json', 'r', encoding='utf-8'))
    print("[OK] Successfully loaded symptom_synonyms.json")
except Exception as e:
    print(f"Failed to load symptom_synonyms.json: {e}")
    sys.exit(1)

try:
    families = json.load(open('data/diseases/disease_families.json', 'r', encoding='utf-8'))
    print("[OK] Successfully loaded disease_families.json")
except Exception as e:
    print(f"Failed to load disease_families.json: {e}")
    sys.exit(1)

try:
    specialties = json.load(open('data/specialties/specialty_mapping.json', 'r', encoding='utf-8'))
    print("[OK] Successfully loaded specialty_mapping.json")
except Exception as e:
    print(f"Failed to load specialty_mapping.json: {e}")
    sys.exit(1)

print("\n--- Running Integrity Checks ---")

# 2. Symptom Taxonomy Integrity
symptom_ids = set()
symptom_names = set()
symptoms = taxonomy.get('symptoms', [])

for idx, sym in enumerate(symptoms):
    sym_id = sym.get('id')
    name = sym.get('name')
    
    if not sym_id:
        errors.append(f"Symptom at index {idx} lacks 'id'")
    elif sym_id in symptom_ids:
        errors.append(f"Duplicate symptom ID: {sym_id}")
    else:
        symptom_ids.add(sym_id)
        
    if not name:
        errors.append(f"Symptom at index {idx} lacks 'name'")
    elif name in symptom_names:
        errors.append(f"Duplicate symptom name: {name}")
    else:
        symptom_names.add(name)

# 3. Related Symptoms Validity
for sym in symptoms:
    name = sym.get('name')
    related = sym.get('related_symptoms', [])
    for r in related:
        if r not in symptom_names:
            errors.append(f"Symptom '{name}' references non-existent related symptom '{r}'")

# 4. Synonym Mappings Cohesion
syn_dict = synonyms.get('synonyms', {})
for syn_key in syn_dict.keys():
    if syn_key not in symptom_names:
        errors.append(f"Synonym mapping key '{syn_key}' is not defined in symptom taxonomy")

# 5. Disease Family Mapping Cohesion
f_dict = families.get('families', {})
df_index = families.get('disease_to_family_index', {})

all_family_diseases = set()
for f_key, f_val in f_dict.items():
    diseases = f_val.get('diseases', [])
    for d in diseases:
        all_family_diseases.add(d)
        if d not in df_index:
            errors.append(f"Disease '{d}' defined in family '{f_key}' lacks an entry in 'disease_to_family_index'")
        elif df_index[d] != f_key:
            errors.append(f"Disease '{d}' family mismatch: defined in family '{f_key}', indexed in '{df_index[d]}'")

for d in df_index.keys():
    if d not in all_family_diseases:
        errors.append(f"Disease '{d}' in 'disease_to_family_index' is not listed under any family in the 'families' block")

# 6. Specialty Mapping Completeness
for d in df_index.keys():
    if d not in specialties:
        errors.append(f"Disease '{d}' from family groupings is missing in 'specialty_mapping.json'")

for d in specialties.keys():
    if d not in df_index:
        print(f"  Note: Disease '{d}' in specialty_mapping.json is not currently defined in disease_families.json")

# 7. Print validation report
if errors:
    print(f"\n[FAIL] Validation failed with {len(errors)} errors:")
    for err in errors:
        print(f"  - {err}")
    sys.exit(1)
else:
    print("\n[PASS] ALL CLINICAL INTEGRITY CHECKS PASSED PERFECTLY!")
    print(f"  - Total Symptoms Validated: {len(symptom_names)}")
    print(f"  - Total Family Groupings Checked: {len(f_dict)}")
    print(f"  - Total Condition Specialist Maps Verified: {len(df_index)}")
    sys.exit(0)
