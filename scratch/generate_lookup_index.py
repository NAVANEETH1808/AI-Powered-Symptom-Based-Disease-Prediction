import json
import os

def generate_index():
    print("Generating optimized symptom lookup index...")
    
    # 1. Load taxonomy and synonyms
    taxonomy = json.load(open('data/symptoms/symptom_taxonomy.json', 'r', encoding='utf-8'))
    synonyms_data = json.load(open('data/synonyms/symptom_synonyms.json', 'r', encoding='utf-8'))
    
    symptoms = taxonomy.get('symptoms', [])
    synonyms_dict = synonyms_data.get('synonyms', {})
    
    # 2. Build structures
    reverse_synonyms = {}
    body_systems = {}
    emergencies = []
    canonical = []
    
    # Add canonicals and build their base lookup
    for sym in symptoms:
        name = sym['name']
        bs = sym['body_system']
        is_em = sym['is_emergency_indicator']
        
        canonical.append(name)
        
        # Add canonical to reverse synonyms
        reverse_synonyms[name] = name
        
        # Add to body systems
        if bs not in body_systems:
            body_systems[bs] = []
        body_systems[bs].append(name)
        
        # Add to emergencies
        if is_em:
            emergencies.append(name)
            
    # Add synonym mappings
    for canonical_name, syn_list in synonyms_dict.items():
        if canonical_name not in reverse_synonyms:
            print(f"  Warning: Synonym target '{canonical_name}' not in taxonomy.")
            continue
            
        for syn in syn_list:
            syn_clean = syn.lower().strip()
            # If already mapped, print warning for conflicts
            if syn_clean in reverse_synonyms and reverse_synonyms[syn_clean] != canonical_name:
                print(f"  Conflict detected: '{syn_clean}' maps to '{reverse_synonyms[syn_clean]}' and '{canonical_name}'")
            reverse_synonyms[syn_clean] = canonical_name
            
    # 3. Create index object
    index = {
        "_meta": {
            "version": "2.0.0",
            "description": "MEDICOVER Optimized Symptom Lookup Index",
            "total_canonical": len(canonical),
            "total_mapped_phrases": len(reverse_synonyms),
            "total_emergencies": len(emergencies)
        },
        "canonical": canonical,
        "reverse_synonyms": reverse_synonyms,
        "body_systems": body_systems,
        "emergencies": emergencies
    }
    
    # Write to file
    os.makedirs('data/symptoms', exist_ok=True)
    with open('data/symptoms/symptom_lookup_index.json', 'w', encoding='utf-8') as f:
        json.dump(index, f, indent=2, ensure_ascii=False)
        
    print(f"[OK] Lookup index successfully generated with {len(reverse_synonyms)} mapped phrases and {len(emergencies)} emergencies.")

if __name__ == '__main__':
    generate_index()
