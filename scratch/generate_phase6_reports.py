import json
import os
from collections import Counter, defaultdict

# Paths
PROFILES_PATH = "data/diseases/disease_profiles.json"
OUTPUT_DIR = "scratch/reports/phase6"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Load data
with open(PROFILES_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)

profiles = data.get("profiles", [])
total_profiles = len(profiles)

print(f"Loaded {total_profiles} disease profiles for analysis.")

# -----------------------------------------------------------------------------
# 1. disease_profile_summary.txt
# -----------------------------------------------------------------------------
spec_summary = defaultdict(list)
all_primary_counts = []
all_secondary_counts = []

for p in profiles:
    spec = p.get("recommended_specialist", "Unknown")
    spec_summary[spec].append(p)
    all_primary_counts.append(len(p.get("primary_symptoms", [])))
    all_secondary_counts.append(len(p.get("secondary_symptoms", [])))

summary_content = []
summary_content.append("================================================================================")
summary_content.append("PHASE 6A: DISEASE PROFILE CLINICAL SUMMARY REPORT")
summary_content.append("================================================================================\n")
summary_content.append(f"Total Disease Profiles: {total_profiles}")
summary_content.append(f"Unique Specialists: {len(spec_summary)}")
summary_content.append(f"Average Primary Symptoms per Profile: {sum(all_primary_counts)/total_profiles:.2f}")
summary_content.append(f"Average Secondary Symptoms per Profile: {sum(all_secondary_counts)/total_profiles:.2f}\n")
summary_content.append("System-by-System / Specialist Distribution:")
summary_content.append("-" * 50)

for spec, spec_list in sorted(spec_summary.items(), key=lambda x: len(x[1]), reverse=True):
    summary_content.append(f"Specialist: {spec}")
    summary_content.append(f"  - Count of Diseases: {len(spec_list)}")
    diseases_str = ", ".join(p["disease"] for p in spec_list)
    summary_content.append(f"  - Profiled Diseases: {diseases_str}")
    summary_content.append("")

with open(os.path.join(OUTPUT_DIR, "disease_profile_summary.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(summary_content))

# -----------------------------------------------------------------------------
# 2. emergency_profile_report.txt
# -----------------------------------------------------------------------------
em_counts = Counter()
red_flags_counter = Counter()
critical_diseases = []

for p in profiles:
    em = p.get("emergency_level", "Unknown")
    em_counts[em] += 1
    for rf in p.get("red_flags", []):
        red_flags_counter[rf] += 1
    if em in ["critical", "high"]:
        critical_diseases.append(p)

emergency_content = []
emergency_content.append("================================================================================")
emergency_content.append("PHASE 6A: CLINICAL EMERGENCY LEVEL AND TRIAGE REPORT")
emergency_content.append("================================================================================\n")
emergency_content.append("Emergency Level Distribution:")
emergency_content.append("-" * 30)
for level in ["critical", "high", "moderate", "low"]:
    emergency_content.append(f"  {level.capitalize()}: {em_counts[level]}")
emergency_content.append("")

emergency_content.append(f"Total Unique Red Flags Across Profiles: {len(red_flags_counter)}")
emergency_content.append("Common Red Flag Symptom Frequencies:")
emergency_content.append("-" * 40)
for rf, count in red_flags_counter.most_common():
    emergency_content.append(f"  - '{rf}': {count} occurrences")
emergency_content.append("")

emergency_content.append(f"High-Risk / Critical Emergency Disease Profiles ({len(critical_diseases)} total):")
emergency_content.append("-" * 60)
for p in sorted(critical_diseases, key=lambda x: x["emergency_level"]):
    emergency_content.append(f"Disease: {p['disease']} [Level: {p['emergency_level'].upper()}]")
    emergency_content.append(f"  Specialist: {p['recommended_specialist']}")
    emergency_content.append(f"  Primary Symptoms: {', '.join(p['primary_symptoms'])}")
    emergency_content.append(f"  Red Flags: {', '.join(p['red_flags']) if p['red_flags'] else 'None'}")
    emergency_content.append("")

with open(os.path.join(OUTPUT_DIR, "emergency_profile_report.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(emergency_content))

# -----------------------------------------------------------------------------
# 3. risk_factor_report.txt
# -----------------------------------------------------------------------------
risk_factor_counter = Counter()
risk_to_diseases = defaultdict(list)

for p in profiles:
    for rf in p.get("risk_factors", []):
        risk_factor_counter[rf] += 1
        risk_to_diseases[rf].append(p["disease"])

risk_content = []
risk_content.append("================================================================================")
risk_content.append("PHASE 6A: EVIDENCE-ALIGNED RISK FACTOR MAPPING REPORT")
summary_content.append("================================================================================\n")
risk_content.append(f"Total Unique Risk Factors Mapped: {len(risk_factor_counter)}\n")
risk_content.append("Risk Factor Frequency and Mapped Diseases:")
risk_content.append("-" * 50)

for rf, count in risk_factor_counter.most_common():
    risk_content.append(f"Risk Factor: '{rf}' ({count} diseases)")
    mapped_dis = ", ".join(risk_to_diseases[rf])
    risk_content.append(f"  Mapped to: {mapped_dis}")
    risk_content.append("")

with open(os.path.join(OUTPUT_DIR, "risk_factor_report.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(risk_content))

# -----------------------------------------------------------------------------
# 4. chronic_vs_acute_report.txt
# -----------------------------------------------------------------------------
dur_counts = Counter()
freq_counts = Counter()
dur_mapping = defaultdict(list)

for p in profiles:
    dur = p.get("typical_duration", "Unknown")
    freq = p.get("typical_frequency", "Unknown")
    dur_counts[dur] += 1
    freq_counts[freq] += 1
    dur_mapping[dur].append(p["disease"])

chronic_content = []
chronic_content.append("================================================================================")
chronic_content.append("PHASE 6A: CHRONICITY AND DURATION PATTERN BREAKDOWN")
chronic_content.append("================================================================================\n")
chronic_content.append("Typical Duration Patterns:")
chronic_content.append("-" * 30)
for dur in ["acute", "chronic", "episodic", "progressive", "recurrent"]:
    chronic_content.append(f"  {dur.capitalize()}: {dur_counts[dur]}")
chronic_content.append("")

chronic_content.append("Typical Frequency Patterns:")
chronic_content.append("-" * 30)
for freq in ["constant", "intermittent", "occasional", "rare", "recurrent"]:
    chronic_content.append(f"  {freq.capitalize()}: {freq_counts[freq]}")
chronic_content.append("")

chronic_content.append("Diseases Grouped by Duration Pattern:")
chronic_content.append("-" * 40)
for dur, dis_list in sorted(dur_mapping.items()):
    chronic_content.append(f"Duration: {dur.upper()} ({len(dis_list)} diseases)")
    chronic_content.append(f"  - " + ", ".join(dis_list))
    chronic_content.append("")

with open(os.path.join(OUTPUT_DIR, "chronic_vs_acute_report.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(chronic_content))

# -----------------------------------------------------------------------------
# 5. differential_diagnosis_report.txt
# -----------------------------------------------------------------------------
mimic_counts = []
overlap_content = []

for p in profiles:
    sim = p.get("similar_conditions", [])
    mimic_counts.append(len(sim))
    overlap_content.append(f"Disease: {p['disease']}")
    overlap_content.append(f"  - Recommended Specialist: {p['recommended_specialist']}")
    overlap_content.append(f"  - Clinical Mimics: {', '.join(sim) if sim else 'None'}")
    overlap_content.append("")

diff_content = []
diff_content.append("================================================================================")
diff_content.append("PHASE 6A: CLINICALLY PLAUSIBLE DIFFERENTIAL DIAGNOSIS REPORT")
diff_content.append("================================================================================\n")
diff_content.append(f"Average Mimics per Profile: {sum(mimic_counts)/total_profiles:.2f}")
diff_content.append(f"Max Mimics in a Profile: {max(mimic_counts)}")
diff_content.append(f"Min Mimics in a Profile: {min(mimic_counts)}\n")
diff_content.append("Medically Plausible Mimic Mappings:")
diff_content.append("-" * 50)
diff_content.extend(overlap_content)

with open(os.path.join(OUTPUT_DIR, "differential_diagnosis_report.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(diff_content))

print("All reports successfully generated in scratch/reports/phase6/")
