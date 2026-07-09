import json
import os

# Load taxonomy
taxonomy = json.load(open('data/symptoms/symptom_taxonomy.json', 'r'))
# Load synonyms
synonyms = json.load(open('data/synonyms/symptom_synonyms.json', 'r'))

symptoms = taxonomy['symptoms']
syn_dict = synonyms['synonyms']

total_symptom_count = len(symptoms)

# Body system counts
body_systems = {}
emergency_count = 0
for sym in symptoms:
    bs = sym['body_system']
    body_systems[bs] = body_systems.get(bs, 0) + 1
    if sym['is_emergency_indicator']:
        emergency_count += 1

# Synonym counts
total_synonyms = 0
mapped_syns = 0
for sym in symptoms:
    name = sym['name']
    if name in syn_dict:
        mapped_syns += 1
        total_synonyms += len(syn_dict[name])

print(f"Total symptoms: {total_symptom_count}")
print("By body system:")
for bs, count in sorted(body_systems.items()):
    print(f"  - {bs}: {count}")
print(f"Emergency symptoms: {emergency_count}")
print(f"Synonym covered symptoms: {mapped_syns}/{total_symptom_count}")
print(f"Total synonym phrases: {total_synonyms}")
