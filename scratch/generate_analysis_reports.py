# generate_analysis_reports.py
"""
Generate Phase 1.5 analysis reports for the cleaned disease-symptom dataset.
The script avoids external dependencies (e.g., tabulate) and writes reports as plain text/CSV files.
Required reports:
1. Dataset Quality Analysis
2. Disease Distribution Report
3. Symptom Ambiguity Report
4. Duplicate Cluster Report
5. Overfitting Risk Report
6. Disease Imbalance Report
7. ML Readiness Score
8. Safe Rebalancing Recommendations
"""

import os
import pandas as pd

# Paths
DATA_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "disease_symptoms_cleaned.csv"))
OUTPUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "reports"))
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Load dataset
df = pd.read_csv(DATA_PATH)

# Helper to write plain text report
def write_report(name, content):
    path = os.path.join(OUTPUT_DIR, f"{name}.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

# 1. Dataset Quality Analysis
quality_lines = []
quality_lines.append(f"Total rows: {len(df)}")
quality_lines.append(f"Total columns: {len(df.columns)}")
quality_lines.append(f"Columns: {', '.join(df.columns)}")
# Detect missing values
missing = df.isnull().sum()
quality_lines.append("\nMissing values per column:\n" + missing.to_string())
write_report("dataset_quality_analysis", "\n".join(quality_lines))

# 2. Disease Distribution Report
if 'Possible_Disease_Normalized' in df.columns:
    disease_counts = df['Possible_Disease_Normalized'].value_counts()
else:
    disease_counts = df['Disease'].value_counts()
report = "Disease distribution (top 20)\n" + disease_counts.head(20).to_string()
write_report("disease_distribution", report)

# 3. Symptom Ambiguity Report
# Same symptom text mapping to multiple diseases
symptom_groups = df.groupby('Symptom_Normalized')['Possible_Disease_Normalized'].nunique()
ambiguous = symptom_groups[symptom_groups > 1]
report = f"Ambiguous symptoms (count >1 disease): {len(ambiguous)}\n" + ambiguous.to_string()
write_report("symptom_ambiguity", report)

# 4. Duplicate Cluster Report
# Duplicate rows based on disease and symptom normalized columns
dup_rows = df.duplicated(subset=['Possible_Disease_Normalized', 'Symptom_Normalized']).sum()
report = f"Exact duplicate rows (disease+symptom): {dup_rows}\n"
write_report("duplicate_cluster", report)

# 5. Overfitting Risk Report (placeholder)
# Identify diseases with very few unique symptoms (potential overfit)
unique_symptoms_per_disease = df.groupby('Possible_Disease_Normalized')['Symptom_Normalized'].nunique()
low_symptom = unique_symptoms_per_disease[unique_symptoms_per_disease <= 2]
report = f"Diseases with <=2 unique symptoms (potential overfit): {len(low_symptom)}\n" + low_symptom.to_string()
write_report("overfitting_risk", report)

# 6. Disease Imbalance Report
# Compute imbalance ratio
max_count = disease_counts.max()
min_count = disease_counts.min()
imbalance_ratio = max_count / max(min_count, 1)
report = f"Max disease count: {max_count}\nMin disease count: {min_count}\nImbalance ratio: {imbalance_ratio:.2f}\n"
write_report("disease_imbalance", report)

# 7. ML Readiness Score
# Simple scoring based on missing values, duplicates, imbalance
score = 100
score -= missing.sum() * 0.1
score -= dup_rows * 0.5
score -= (imbalance_ratio - 1) * 0.2
score = max(0, min(100, round(score, 2)))
report = f"ML Readiness Score (0-100): {score}\n"
write_report("ml_readiness_score", report)

# 8. Safe Rebalancing Recommendations
rec_lines = []
rec_lines.append("Rebalancing suggestions:\n")
rec_lines.append("- Consider up‑sampling under‑represented diseases (those with <10 samples).")
rec_lines.append("- For over‑represented diseases (>5% of total), consider down‑sampling or merging similar aliases using the provided mapping.")
rec_lines.append("- Review ambiguous symptoms list and decide if they need clarification or separate entries.")
write_report("rebalancing_recommendations", "\n".join(rec_lines))

print(f"Reports generated in {OUTPUT_DIR}")
