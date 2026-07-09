import pandas as pd
import pathlib
import re
import json

# Paths
PROJECT_ROOT = pathlib.Path(r"c:/Users/nalma/OneDrive/Desktop/MEDICOVER FORNTEND")
CSV_PATH = PROJECT_ROOT / "disease_symptoms.csv"
CLEANED_CSV_PATH = PROJECT_ROOT / "disease_symptoms_cleaned.csv"
SCRATCH_DIR = PROJECT_ROOT / "scratch"
SCRATCH_DIR.mkdir(exist_ok=True)

# Report file paths
DATA_QUALITY_REPORT = SCRATCH_DIR / "data_quality_report.md"
DUPLICATE_REPORT = SCRATCH_DIR / "duplicate_report.md"
NORMALIZATION_REPORT = SCRATCH_DIR / "normalization_report.md"
RISK_ANALYSIS_REPORT = SCRATCH_DIR / "risk_analysis_report.md"

# Load CSV safely
print("Loading dataset...")
try:
    df = pd.read_csv(CSV_PATH)
except Exception as e:
    raise RuntimeError(f"Failed to read CSV: {e}")

original_row_count = len(df)

# ---------- Data Quality Checks ----------
# Identify missing disease or symptom
missing_disease = df["Possible_Disease"].isna() if "Possible_Disease" in df.columns else pd.Series([False]*len(df))
missing_symptom = df["Symptom"].isna() if "Symptom" in df.columns else pd.Series([False]*len(df))
missing_rows = df[missing_disease | missing_symptom]

# Detect severity columns
severity_candidates = [c for c in df.columns if c.lower() in {"severity", "pain_severity", "severitylevel"}]
if len(severity_candidates) > 1:
    severity_warning = f"Multiple severity columns detected: {severity_candidates}. No column will be renamed."
elif len(severity_candidates) == 0:
    severity_warning = "No severity column detected."
else:
    severity_warning = None

# ---------- Duplicate Detection ----------
# Exact duplicate rows
exact_duplicates = df[df.duplicated(keep=False)]
# Duplicate disease names (case‑insensitive)
if "Possible_Disease" in df.columns:
    disease_lower = df["Possible_Disease"].astype(str).str.lower()
    dup_disease_mask = disease_lower.duplicated(keep=False)
    duplicate_diseases = df[dup_disease_mask]
else:
    duplicate_diseases = pd.DataFrame()
# Semantic duplicate symptoms (normalize text then compare)
if "Symptom" in df.columns:
    def normalize_symptom(text):
        txt = str(text).lower()
        txt = re.sub(r"[\s_-]+", " ", txt)
        txt = txt.strip()
        return txt
    symptom_norm = df["Symptom"].apply(normalize_symptom)
    dup_symptom_mask = symptom_norm.duplicated(keep=False)
    duplicate_symptoms = df[dup_symptom_mask]
else:
    duplicate_symptoms = pd.DataFrame()

# ---------- Normalization ----------
# Alias mappings
DISEASE_ALIASES = {
    "heart attack": "Myocardial Infarction",
    "pcod": "PCOS",
    "high bp": "Hypertension",
}
SYMPTOM_ALIASES = {
    "ache": "pain",
    "soreness": "pain",
    "burning sensation": "burning",
    "tingling sensation": "tingling",
}

# Helper functions
def map_alias(value, mapping):
    key = str(value).strip().lower()
    return mapping.get(key, value)

# Apply disease alias mapping safely
if "Possible_Disease" in df.columns:
    df["Possible_Disease_Normalized"] = df["Possible_Disease"].apply(lambda x: map_alias(x, DISEASE_ALIASES))
else:
    df["Possible_Disease_Normalized"] = df["Possible_Disease"]

# Apply symptom alias mapping safely
if "Symptom" in df.columns:
    df["Symptom_Normalized"] = df["Symptom"].apply(lambda x: map_alias(x, SYMPTOM_ALIASES))
else:
    df["Symptom_Normalized"] = df["Symptom"]

# Track unmapped aliases (those not changed)
unmapped_disease = set(df["Possible_Disease"]).difference({k.title() for k in DISEASE_ALIASES.keys()})
unmapped_symptom = set(df["Symptom"]).difference({k for k in SYMPTOM_ALIASES.keys()})

# ---------- Cleaning ----------
# Remove rows with missing critical fields after normalization
clean_df = df.copy()
clean_df = clean_df[~(clean_df["Possible_Disease_Normalized"].isna() | clean_df["Symptom_Normalized"].isna())]

# Optionally drop exact duplicate rows (keep first)
clean_df = clean_df.drop_duplicates()

cleaned_row_count = len(clean_df)

# ---------- Write Cleaned CSV ----------
clean_df.to_csv(CLEANED_CSV_PATH, index=False)

# ---------- Generate Reports ----------
def write_md(path, content):
    path.write_text(content, encoding="utf-8")

# Data Quality Report
dq_content = f"# Data Quality Report\n\n- Original row count: {original_row_count}\n- Rows with missing disease or symptom: {len(missing_rows)}\n- Rows removed due to missing critical fields: {len(df) - len(clean_df)}\n- Final row count after cleaning: {cleaned_row_count}\n"
if severity_warning:
    dq_content += f"- Severity column issue: {severity_warning}\n"
write_md(DATA_QUALITY_REPORT, dq_content)

# Duplicate Report
dup_content = "# Duplicate Report\n\n## Exact duplicate rows\n"
if not exact_duplicates.empty:
    dup_content += exact_duplicates.to_markdown(index=False) + "\n"
else:
    dup_content += "None found.\n"

dup_content += "\n## Duplicate disease names (case‑insensitive)\n"
if not duplicate_diseases.empty:
    dup_content += duplicate_diseases[["Possible_Disease", "Possible_Disease_Normalized"]].drop_duplicates().to_markdown(index=False) + "\n"
else:
    dup_content += "None found.\n"

dup_content += "\n## Duplicate symptom meanings (after basic normalization)\n"
if not duplicate_symptoms.empty:
    dup_content += duplicate_symptoms[["Symptom", "Symptom_Normalized"]].drop_duplicates().to_markdown(index=False) + "\n"
else:
    dup_content += "None found.\n"
write_md(DUPLICATE_REPORT, dup_content)

# Normalization Report
norm_content = "# Normalization Report\n\n## Disease alias mapping applied\n"
for orig, norm in zip(df["Possible_Disease"], df["Possible_Disease_Normalized"]):
    if orig != norm:
        norm_content += f"- `{orig}` → `{norm}`\n"
if not any(df["Possible_Disease"] != df["Possible_Disease_Normalized"]):
    norm_content += "No disease aliases were changed.\n"

norm_content += "\n## Symptom alias mapping applied\n"
for orig, norm in zip(df["Symptom"], df["Symptom_Normalized"]):
    if orig != norm:
        norm_content += f"- `{orig}` → `{norm}`\n"
if not any(df["Symptom"] != df["Symptom_Normalized"]):
    norm_content += "No symptom aliases were changed.\n"

norm_content += "\n## Unmapped / uncertain entries (logged for review)\n"
if unmapped_disease:
    norm_content += "### Unmapped disease values\n"
    for val in sorted(unmapped_disease):
        norm_content += f"- `{val}`\n"
if unmapped_symptom:
    norm_content += "### Unmapped symptom values\n"
    for val in sorted(unmapped_symptom):
        norm_content += f"- `{val}`\n"
write_md(NORMALIZATION_REPORT, norm_content)

# Risk Analysis Report
risk_content = "# Risk Analysis Report\n\n- Rows removed due to missing disease or symptom: {len(df) - len(clean_df)}\n- Potential ambiguous disease aliases: see Normalization Report under Unmapped disease values.\n- Potential ambiguous symptom aliases: see Normalization Report under Unmapped symptom values.\n- Multiple severity columns detected: {', '.join(severity_candidates) if len(severity_candidates)>1 else 'None'}\n- No aggressive merging of distinct medical conditions performed.\n"
write_md(RISK_ANALYSIS_REPORT, risk_content)

print("Cleaning complete. Reports generated in scratch/.")
