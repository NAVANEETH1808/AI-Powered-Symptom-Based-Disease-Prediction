import pandas as pd, pathlib, re, json

PROJECT_ROOT = pathlib.Path(r"c:/Users/nalma/OneDrive/Desktop/MEDICOVER FORNTEND")
CSV_PATH = PROJECT_ROOT / "disease_symptoms.csv"
SCRATCH = PROJECT_ROOT / "scratch"
SCRATCH.mkdir(exist_ok=True)

# Report paths
DQ = SCRATCH / "data_quality_report.md"
DR = SCRATCH / "duplicate_report.md"
NR = SCRATCH / "normalization_report.md"
RA = SCRATCH / "risk_analysis_report.md"

# Load data
print("Loading CSV for report generation...")
df = pd.read_csv(CSV_PATH)
orig_rows = len(df)

# Missing disease or symptom
missing_disease = df["Possible_Disease"].isna() if "Possible_Disease" in df.columns else pd.Series([False]*orig_rows)
missing_symptom = df["Symptom"].isna() if "Symptom" in df.columns else pd.Series([False]*orig_rows)
missing_rows = df[missing_disease | missing_symptom]

# Severity columns detection
sev_cols = [c for c in df.columns if c.lower() in {"severity", "pain_severity", "severitylevel"}]
sev_warning = None
if len(sev_cols) > 1:
    sev_warning = f"Multiple severity columns detected: {sev_cols}. No column will be renamed."
elif len(sev_cols) == 0:
    sev_warning = "No severity column detected."

# Duplicate detection
exact_dups = df[df.duplicated(keep=False)]
# Disease duplicates (case‑insensitive)
if "Possible_Disease" in df.columns:
    disease_lower = df["Possible_Disease"].astype(str).str.lower()
    dup_disease_mask = disease_lower.duplicated(keep=False)
    dup_diseases = df[dup_disease_mask]
else:
    dup_diseases = pd.DataFrame()
# Symptom semantic duplicates (basic normalize)
if "Symptom" in df.columns:
    def norm_sym(txt):
        return re.sub(r"[\s_-]+", " ", str(txt).lower()).strip()
    sym_norm = df["Symptom"].apply(norm_sym)
    dup_sym_mask = sym_norm.duplicated(keep=False)
    dup_symptoms = df[dup_sym_mask]
else:
    dup_symptoms = pd.DataFrame()

# Alias mappings (same as cleaning script)
DISEASE_ALIASES = {"heart attack": "Myocardial Infarction", "pcod": "PCOS", "high bp": "Hypertension"}
SYMPTOM_ALIASES = {"ache": "pain", "soreness": "pain", "burning sensation": "burning", "tingling sensation": "tingling"}

def map_alias(val, mapping):
    key = str(val).strip().lower()
    return mapping.get(key, val)

if "Possible_Disease" in df.columns:
    df["Possible_Disease_Normalized"] = df["Possible_Disease"].apply(lambda x: map_alias(x, DISEASE_ALIASES))
else:
    df["Possible_Disease_Normalized"] = df["Possible_Disease"]
if "Symptom" in df.columns:
    df["Symptom_Normalized"] = df["Symptom"].apply(lambda x: map_alias(x, SYMPTOM_ALIASES))
else:
    df["Symptom_Normalized"] = df["Symptom"]

# Unmapped values (those not changed by alias mapping)
unmapped_disease = set(df["Possible_Disease"]).difference({k.title() for k in DISEASE_ALIASES.keys()})
unmapped_symptom = set(df["Symptom"]).difference(set(SYMPTOM_ALIASES.keys()))

# ---------- Write Reports ----------

def write(path, text):
    path.write_text(text, encoding="utf-8")

# Data Quality Report
dq = f"# Data Quality Report\n\n- Original row count: {orig_rows}\n- Rows with missing disease or symptom: {len(missing_rows)}\n- Final row count after cleaning (no removals here): {orig_rows - len(missing_rows)}\n"
if sev_warning:
    dq += f"- Severity column issue: {sev_warning}\n"
write(DQ, dq)

# Duplicate Report
rep = "# Duplicate Report\n\n## Exact duplicate rows\n"
if not exact_dups.empty:
    rep += exact_dups.head(20).to_markdown(index=False) + "\n... (truncated)\n"
else:
    rep += "None found.\n"
rep += "\n## Duplicate disease names (case‑insensitive)\n"
if not dup_diseases.empty:
    rep += dup_diseases[["Possible_Disease"]].drop_duplicates().to_markdown(index=False) + "\n"
else:
    rep += "None found.\n"
rep += "\n## Duplicate symptom meanings (basic normalization)\n"
if not dup_symptoms.empty:
    rep += dup_symptoms[["Symptom"]].drop_duplicates().to_markdown(index=False) + "\n"
else:
    rep += "None found.\n"
write(DR, rep)

# Normalization Report
norm = "# Normalization Report\n\n## Disease alias mapping applied\n"
changed = False
for orig, normed in zip(df["Possible_Disease"], df["Possible_Disease_Normalized"]):
    if orig != normed:
        norm += f"- `{orig}` → `{normed}`\n"
        changed = True
if not changed:
    norm += "No disease aliases were changed.\n"

norm += "\n## Symptom alias mapping applied\n"
changed = False
for orig, normed in zip(df["Symptom"], df["Symptom_Normalized"]):
    if orig != normed:
        norm += f"- `{orig}` → `{normed}`\n"
        changed = True
if not changed:
    norm += "No symptom aliases were changed.\n"

norm += "\n## Unmapped / uncertain entries\n"
if unmapped_disease:
    norm += "### Unmapped disease values\n"
    for v in sorted(unmapped_disease):
        norm += f"- `{v}`\n"
if unmapped_symptom:
    norm += "### Unmapped symptom values\n"
    for v in sorted(unmapped_symptom):
        norm += f"- `{v}`\n"
write(NR, norm)

# Risk Analysis Report
risk = f"# Risk Analysis Report\n\n- Rows with missing disease or symptom: {len(missing_rows)}\n- Potential ambiguous disease aliases: see Normalization Report (unmapped disease values).\n- Potential ambiguous symptom aliases: see Normalization Report (unmapped symptom values).\n- Severity column issue: {sev_warning or 'None'}\n- No aggressive merging of distinct medical conditions performed.\n"
write(RA, risk)

print("Reports regenerated in scratch/.")
