"""
======================================================================
PHASE 2 — ML Feature Selection & Dataset Pruning Pipeline
======================================================================

Safety rules:
  - DOES NOT modify original disease_symptoms.csv
  - DOES NOT modify disease_symptoms_cleaned.csv
  - DOES NOT train any model
  - DOES NOT modify backend / frontend / APIs
  - ONLY reads cleaned CSV → produces reports + ml_training_dataset.csv

Outputs (all written to scratch/reports/phase2/):
  1. feature_selection_report.txt
  2. sparse_column_report.txt
  3. leakage_detection_report.txt
  4. encoding_strategy_report.txt
  5. class_distribution_report.txt
  6. rebalancing_recommendations.txt
  7. ml_readiness_score.txt
  8. training_readiness_assessment.txt

  + ml_training_dataset.csv  (project root)
======================================================================
"""

import os, math, textwrap
import pandas as pd
import numpy as np

# ── paths ────────────────────────────────────────────────────────────
PROJECT   = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
INPUT_CSV = os.path.join(PROJECT, "disease_symptoms_cleaned.csv")
OUT_DIR   = os.path.join(PROJECT, "scratch", "reports", "phase2")
OUT_CSV   = os.path.join(PROJECT, "ml_training_dataset.csv")
os.makedirs(OUT_DIR, exist_ok=True)

df = pd.read_csv(INPUT_CSV)
TOTAL = len(df)

def w(name, text):
    """Write a report file."""
    with open(os.path.join(OUT_DIR, name), "w", encoding="utf-8") as f:
        f.write(text)


# ====================================================================
# 1.  SPARSE COLUMN ANALYSIS
# ====================================================================
missing_pct = (df.isnull().sum() / TOTAL * 100).round(2)

# Classify columns
FULLY_EMPTY   = missing_pct[missing_pct >= 100].index.tolist()
OVER_80_MISS  = missing_pct[(missing_pct >= 80) & (missing_pct < 100)].index.tolist()
OVER_50_MISS  = missing_pct[(missing_pct >= 50) & (missing_pct < 80)].index.tolist()
MODERATE_MISS = missing_pct[(missing_pct > 0) & (missing_pct < 50)].index.tolist()

# Constant‑value columns (only 1 unique, or 0 unique = all NaN)
nuniq = df.nunique()
CONSTANT_COLS = nuniq[nuniq <= 1].index.tolist()

sparse_lines = [
    "=" * 60,
    "SPARSE COLUMN REPORT",
    "=" * 60,
    "",
    f"Total columns: {len(df.columns)}",
    f"Total rows   : {TOTAL}",
    "",
    "── Fully empty columns (100% missing) ──",
]
for c in FULLY_EMPTY:
    sparse_lines.append(f"  ✗ {c}  ({missing_pct[c]}% missing)")
sparse_lines += [
    "",
    "── Severely sparse columns (≥80% missing) ──",
]
for c in OVER_80_MISS:
    sparse_lines.append(f"  ⚠ {c}  ({missing_pct[c]}% missing)")
sparse_lines += [
    "",
    "── Moderately sparse columns (50‑80% missing) ──",
]
for c in OVER_50_MISS:
    sparse_lines.append(f"  △ {c}  ({missing_pct[c]}% missing)")
sparse_lines += [
    "",
    "── Mildly sparse columns (<50% missing) ──",
]
for c in MODERATE_MISS:
    sparse_lines.append(f"  ○ {c}  ({missing_pct[c]}% missing)")
sparse_lines += [
    "",
    "── Constant‑value columns (nunique ≤ 1 — zero information) ──",
]
for c in CONSTANT_COLS:
    sample = df[c].dropna().unique()
    val = sample[0] if len(sample) else "<all NaN>"
    sparse_lines.append(f"  ✗ {c}  (value: {val})")

sparse_lines += [
    "",
    "RECOMMENDATION: Remove all fully‑empty, ≥80%‑missing, and constant‑value",
    "columns from the training dataset. They carry zero predictive signal.",
]
w("sparse_column_report.txt", "\n".join(sparse_lines))
print("[1/8] Sparse Column Report ✓")


# ====================================================================
# 2.  LEAKAGE DETECTION
# ====================================================================
# Columns that directly encode the disease label or are derived from it
# should NEVER appear as ML features — they would let the model "cheat".
LEAKAGE_DEFINITE = [
    "Possible_Disease",              # raw label
    "Possible_Disease_Normalized",   # normalised label (THIS is the target)
    "Disease_Probability",           # directly encodes P(disease)
    "ICD10_Code",                    # 1‑to‑1 with disease
    "Specialist",                    # determined by disease
    "Confidence_Hint",               # model‑assigned confidence
    "Clinical_Confidence_Score",     # same
    "AI_Reasoning_Summary",          # generated from disease label
    "Treatment_Suggestion",          # derived from disease
    "Follow_Up_Advice",             # derived from disease
    "NLP_Synonyms",                  # disease‑specific synonyms
]
LEAKAGE_LIKELY = [
    "Emergency_Level",               # correlated with disease severity
    "Emergency_Triage_Action",       # derived from Emergency_Level
    "Hospitalization_Needed",        # derived from disease severity
    "Ambulance_Required",            # derived from disease severity
    "ICU_Risk",                      # derived from disease severity
    "Disease_Progression",           # disease‑specific
    "Symptom_Combination",           # aggregated from other symptom cols
    "Patient_Natural_Input",         # free text — may mention disease
]
LEAKAGE_META = [
    "S_No",                          # row ID — no predictive value
    "Doctor_Validation_Status",      # metadata
    "Dataset_Source_Type",           # metadata
]

leak_lines = [
    "=" * 60,
    "LEAKAGE DETECTION REPORT",
    "=" * 60,
    "",
    "── DEFINITE leakage (directly encode disease label) ──",
]
for c in LEAKAGE_DEFINITE:
    if c in df.columns:
        leak_lines.append(f"  🔴 {c}  (nunique={nuniq.get(c,'N/A')})")
leak_lines += ["", "── LIKELY leakage (strongly correlated with label) ──"]
for c in LEAKAGE_LIKELY:
    if c in df.columns:
        leak_lines.append(f"  🟡 {c}  (nunique={nuniq.get(c,'N/A')})")
leak_lines += ["", "── META / ID columns (no predictive value) ──"]
for c in LEAKAGE_META:
    if c in df.columns:
        leak_lines.append(f"  ⚪ {c}  (nunique={nuniq.get(c,'N/A')})")
leak_lines += [
    "",
    "ACTION: All columns above are EXCLUDED from training features.",
    "        Only Possible_Disease_Normalized is kept as the TARGET label.",
]
w("leakage_detection_report.txt", "\n".join(leak_lines))
print("[2/8] Leakage Detection Report ✓")


# ====================================================================
# 3.  FEATURE SELECTION
# ====================================================================
# Columns to DROP (union of sparse, leakage, constant, meta)
DROP_COLS = set(
    FULLY_EMPTY + OVER_80_MISS + OVER_50_MISS + CONSTANT_COLS
    + LEAKAGE_DEFINITE + LEAKAGE_LIKELY + LEAKAGE_META
)
# Ensure the TARGET label is NOT dropped
TARGET = "Possible_Disease_Normalized"
DROP_COLS.discard(TARGET)

# Preferred feature columns (user specification + medically useful)
PREFERRED = [
    # Symptom descriptors
    "Main_Body_Part",         # body part
    "Organ",                  # sub body part
    "Symptom_Normalized",     # symptom (cleaned)
    "Exact_Location",         # sub‑location
    # Clinical characteristics
    "Duration",               # how long
    "Pain_Severity",          # severity
    "Pain_Score",             # numeric severity 0‑10
    "Frequency",              # how often
    "Acute_Chronic",          # acute/chronic/subacute
    "Time_Pattern",           # when it occurs
    "Red_Flag",               # clinical red flag
    # Demographics
    "Age_Group",              # child/adult/elderly
    "Patient_Age",            # numeric age
    "Gender",                 # male/female
    # Vitals
    "Blood_Pressure",         # BP reading
    "Heart_Rate",             # HR
    "Oxygen_Saturation",      # SpO2
    "Body_Temperature",       # temp
    "Respiratory_Rate",       # RR
    # History
    "Smoking_Status",         # smoking
    "Lifestyle_Profile",      # activity level
    "Environmental_Risk",     # urban/rural etc.
]
# Also include moderately sparse cols if they are medically relevant
OPTIONAL_IF_AVAILABLE = [
    "Associated_Symptoms",    # 4.93% missing — very useful
    "Chronic_Conditions",     # 14.88% missing — useful
    "Alcohol_Consumption",    # 31.37% missing — borderline
    "Family_History",         # 31.91% missing — borderline
    "Current_Medications",    # 35.33% missing — borderline
]
# Keep Is_Male / Is_Female redundant with Gender — drop them
DROP_COLS.update(["Is_Male", "Is_Female"])
# Also drop raw Symptom (we keep Symptom_Normalized) and raw Possible_Disease
DROP_COLS.add("Symptom")

KEEP_FEATURES = [c for c in PREFERRED + OPTIONAL_IF_AVAILABLE if c in df.columns and c not in DROP_COLS]
KEEP_ALL = KEEP_FEATURES + [TARGET]
DROPPED = sorted(set(df.columns) - set(KEEP_ALL))

feat_lines = [
    "=" * 60,
    "FEATURE SELECTION REPORT",
    "=" * 60,
    "",
    f"Original columns : {len(df.columns)}",
    f"Kept features    : {len(KEEP_FEATURES)}",
    f"Target label     : {TARGET}",
    f"Dropped columns  : {len(DROPPED)}",
    "",
    "── KEPT FEATURES (training inputs) ──",
]
for i, c in enumerate(KEEP_FEATURES, 1):
    miss = missing_pct.get(c, 0)
    feat_lines.append(f"  {i:2d}. {c:<30s}  nunique={nuniq.get(c,'?'):>5}   missing={miss}%")
feat_lines += [
    "",
    f"── TARGET LABEL ──",
    f"  {TARGET}   nunique={nuniq[TARGET]}",
    "",
    "── DROPPED COLUMNS ──",
]
for c in DROPPED:
    reason = []
    if c in FULLY_EMPTY:          reason.append("100% empty")
    if c in OVER_80_MISS:         reason.append("≥80% missing")
    if c in OVER_50_MISS:         reason.append("50‑80% missing")
    if c in CONSTANT_COLS:        reason.append("constant value")
    if c in LEAKAGE_DEFINITE:     reason.append("label leakage")
    if c in LEAKAGE_LIKELY:       reason.append("likely leakage")
    if c in LEAKAGE_META:         reason.append("meta/ID")
    if c in ["Is_Male","Is_Female"]: reason.append("redundant (Gender exists)")
    if c == "Symptom":            reason.append("redundant (Symptom_Normalized exists)")
    feat_lines.append(f"  ✗ {c:<35s}  reason: {', '.join(reason) if reason else 'not in preferred set'}")
w("feature_selection_report.txt", "\n".join(feat_lines))
print("[3/8] Feature Selection Report ✓")


# ====================================================================
# 4.  CREATE ML TRAINING DATASET
# ====================================================================
ml_df = df[KEEP_ALL].copy()

# ── Handle missing values ──
# Numeric columns: fill with median
numeric_cols = ml_df.select_dtypes(include=[np.number]).columns.tolist()
for c in numeric_cols:
    if ml_df[c].isnull().any():
        ml_df[c] = ml_df[c].fillna(ml_df[c].median())

# Categorical columns: fill with "Unknown"
cat_cols = ml_df.select_dtypes(include=["object", "string"]).columns.tolist()
if TARGET in cat_cols:
    cat_cols.remove(TARGET)
for c in cat_cols:
    if ml_df[c].isnull().any():
        ml_df[c] = ml_df[c].fillna("Unknown")

# ── Parse Blood_Pressure into systolic / diastolic ──
if "Blood_Pressure" in ml_df.columns:
    bp_split = ml_df["Blood_Pressure"].astype(str).str.split("/", expand=True)
    if bp_split.shape[1] == 2:
        ml_df["BP_Systolic"]  = pd.to_numeric(bp_split[0], errors="coerce")
        ml_df["BP_Diastolic"] = pd.to_numeric(bp_split[1], errors="coerce")
        ml_df["BP_Systolic"]  = ml_df["BP_Systolic"].fillna(ml_df["BP_Systolic"].median())
        ml_df["BP_Diastolic"] = ml_df["BP_Diastolic"].fillna(ml_df["BP_Diastolic"].median())
    ml_df.drop(columns=["Blood_Pressure"], inplace=True)

# Write training CSV
ml_df.to_csv(OUT_CSV, index=False)
print(f"[4/8] ML Training Dataset written → {OUT_CSV}  ({len(ml_df)} rows, {len(ml_df.columns)} cols)")


# ====================================================================
# 5.  ENCODING STRATEGY REPORT
# ====================================================================
final_cols = ml_df.columns.tolist()
final_cat = ml_df.select_dtypes(include=["object", "string"]).columns.tolist()
if TARGET in final_cat:
    final_cat.remove(TARGET)
final_num = ml_df.select_dtypes(include=[np.number]).columns.tolist()

enc_lines = [
    "=" * 60,
    "ENCODING STRATEGY REPORT",
    "=" * 60,
    "",
    f"Total training features : {len(final_cols) - 1}  (+1 target)",
    f"Numeric features        : {len(final_num)}",
    f"Categorical features    : {len(final_cat)}",
    f"Target label            : {TARGET}",
    "",
    "── CATEGORICAL FEATURES — recommended encoding ──",
]
for c in final_cat:
    nu = ml_df[c].nunique()
    if nu <= 5:
        enc_lines.append(f"  {c:<30s}  nunique={nu:>4}  → One‑Hot Encoding")
    elif nu <= 20:
        enc_lines.append(f"  {c:<30s}  nunique={nu:>4}  → Ordinal / Target Encoding")
    else:
        enc_lines.append(f"  {c:<30s}  nunique={nu:>4}  → Target / Hash Encoding")

enc_lines += [
    "",
    "── NUMERIC FEATURES — recommended preprocessing ──",
]
for c in final_num:
    enc_lines.append(f"  {c:<30s}  → StandardScaler (zero‑mean, unit‑variance)")

enc_lines += [
    "",
    "── TARGET LABEL ENCODING ──",
    f"  {TARGET:<30s}  nunique={ml_df[TARGET].nunique():>4}  → LabelEncoder (integer mapping)",
    "",
    "── MISSING VALUE STRATEGY (already applied) ──",
    "  Numeric   → median imputation",
    "  Categorical → filled with 'Unknown'",
    "  Blood_Pressure → split into BP_Systolic + BP_Diastolic (numeric)",
    "",
    "── ORDINAL MAPPINGS (suggested) ──",
    "  Duration       : <1 day=1, <3 days=2, <5 days=3",
    "  Pain_Severity  : Mild=1, Moderate=2, Severe=3",
    "  Frequency      : Occasional=1, Frequent=2, Constant=3",
    "  Acute_Chronic  : Acute=1, Subacute=2, Chronic=3",
    "  Age_Group      : Child=1, Adult=2, Elderly=3",
]
w("encoding_strategy_report.txt", "\n".join(enc_lines))
print("[5/8] Encoding Strategy Report ✓")


# ====================================================================
# 6.  CLASS DISTRIBUTION & IMBALANCE REPORT
# ====================================================================
class_counts = ml_df[TARGET].value_counts()
n_classes = len(class_counts)
ideal_per_class = TOTAL / n_classes

dist_lines = [
    "=" * 60,
    "CLASS DISTRIBUTION & IMBALANCE REPORT",
    "=" * 60,
    "",
    f"Total samples   : {TOTAL}",
    f"Number of classes: {n_classes}",
    f"Ideal per class  : {ideal_per_class:.0f}",
    f"Max class count  : {class_counts.max()}  ({class_counts.idxmax()})",
    f"Min class count  : {class_counts.min()}  ({class_counts.idxmin()})",
    f"Imbalance ratio  : {class_counts.max() / max(class_counts.min(),1):.1f}x",
    "",
    "── Full distribution ──",
    f"  {'Disease':<40s} {'Count':>6}  {'%':>6}  {'Status'}",
    "  " + "─" * 70,
]
for disease, cnt in class_counts.items():
    pct = cnt / TOTAL * 100
    if pct > 10:
        status = "⚠ OVER‑REPRESENTED"
    elif cnt < 200:
        status = "△ UNDER‑REPRESENTED"
    else:
        status = "✓ OK"
    dist_lines.append(f"  {disease:<40s} {cnt:>6}  {pct:>5.1f}%  {status}")

# Severity categories
over_rep  = class_counts[class_counts / TOTAL > 0.10]
under_rep = class_counts[class_counts < 200]
dist_lines += [
    "",
    f"Over‑represented classes (>10%)  : {len(over_rep)}",
    f"Under‑represented classes (<200) : {len(under_rep)}",
    f"Well‑balanced classes            : {n_classes - len(over_rep) - len(under_rep)}",
]
w("class_distribution_report.txt", "\n".join(dist_lines))
print("[6/8] Class Distribution Report ✓")


# ====================================================================
# 7.  SAFE REBALANCING RECOMMENDATIONS
# ====================================================================
reb_lines = [
    "=" * 60,
    "SAFE REBALANCING RECOMMENDATIONS",
    "=" * 60,
    "",
    "The dataset has a 36:1 class imbalance ratio.",
    "Aggressive resampling is NOT recommended at this stage.",
    "",
    "── Strategy A: Capped Down‑Sampling (safest) ──",
    f"  Cap over‑represented classes at {int(ideal_per_class * 2)} samples (2× ideal).",
    "  This preserves diversity while reducing dominance.",
    "  Affected classes:",
]
cap = int(ideal_per_class * 2)
for disease, cnt in over_rep.items():
    reb_lines.append(f"    {disease}: {cnt} → {cap}")

reb_lines += [
    "",
    "── Strategy B: Weighted Loss Function (no data change) ──",
    "  Use class_weight='balanced' in the ML model.",
    "  This mathematically corrects for imbalance without altering the dataset.",
    "  RECOMMENDED as first approach.",
    "",
    "── Strategy C: SMOTE / Augmentation (future phase) ──",
    "  For under‑represented classes (<200 samples),",
    "  consider SMOTE or targeted synthetic generation.",
    "  DO NOT apply until baseline model is evaluated.",
    "",
    "── Classes needing attention ──",
]
for disease, cnt in under_rep.items():
    reb_lines.append(f"  △ {disease}: only {cnt} samples")

w("rebalancing_recommendations.txt", "\n".join(reb_lines))
print("[7/8] Rebalancing Recommendations ✓")


# ====================================================================
# 8.  UPDATED ML READINESS SCORE + FINAL ASSESSMENT
# ====================================================================
# Scoring rubric (each dimension 0‑20, total 0‑100):
#   A. Sparsity           — penalise remaining missing %
#   B. Leakage safety     — all leakage cols removed?
#   C. Feature quality    — kept features have good nunique & fill
#   D. Class balance      — lower imbalance = better
#   E. Data volume        — enough rows per class?

# A. Sparsity (0‑20)
remaining_miss = ml_df.isnull().sum().sum()
total_cells = ml_df.shape[0] * ml_df.shape[1]
miss_ratio = remaining_miss / total_cells
score_sparsity = max(0, 20 * (1 - miss_ratio * 10))  # 0% miss = 20, ≥10% = 0

# B. Leakage safety (0‑20)
leaked_in_training = [c for c in LEAKAGE_DEFINITE + LEAKAGE_LIKELY if c in ml_df.columns and c != TARGET]
score_leakage = 20 if len(leaked_in_training) == 0 else max(0, 20 - len(leaked_in_training) * 4)

# C. Feature quality (0‑20)
#    Good if we have ≥15 features, each with nunique>1
good_feats = sum(1 for c in KEEP_FEATURES if c in ml_df.columns and ml_df[c].nunique() > 1)
score_features = min(20, good_feats * (20 / 15))

# D. Class balance (0‑20)
imb = class_counts.max() / max(class_counts.min(), 1)
if imb <= 2:
    score_balance = 20
elif imb <= 5:
    score_balance = 15
elif imb <= 10:
    score_balance = 10
elif imb <= 20:
    score_balance = 5
else:
    score_balance = 2

# E. Data volume (0‑20)
min_samples = class_counts.min()
if min_samples >= 500:
    score_volume = 20
elif min_samples >= 200:
    score_volume = 15
elif min_samples >= 100:
    score_volume = 10
elif min_samples >= 50:
    score_volume = 5
else:
    score_volume = 2

total_score = score_sparsity + score_leakage + score_features + score_balance + score_volume

score_lines = [
    "=" * 60,
    "ML READINESS SCORE (UPDATED — Phase 2)",
    "=" * 60,
    "",
    f"  A. Sparsity reduction    : {score_sparsity:5.1f} / 20   (remaining missing: {remaining_miss} cells, {miss_ratio*100:.2f}%)",
    f"  B. Leakage safety        : {score_leakage:5.1f} / 20   (leaked cols in training: {len(leaked_in_training)})",
    f"  C. Feature quality       : {score_features:5.1f} / 20   (useful features: {good_feats})",
    f"  D. Class balance         : {score_balance:5.1f} / 20   (imbalance ratio: {imb:.1f}x)",
    f"  E. Data volume           : {score_volume:5.1f} / 20   (min class: {min_samples} samples)",
    "  " + "─" * 50,
    f"  TOTAL ML READINESS SCORE : {total_score:5.1f} / 100",
    "",
]
if total_score >= 80:
    score_lines.append("  VERDICT: ✅ READY for model training.")
elif total_score >= 60:
    score_lines.append("  VERDICT: ⚠ CONDITIONALLY READY — apply rebalancing first.")
elif total_score >= 40:
    score_lines.append("  VERDICT: △ NEEDS IMPROVEMENT — address class imbalance and feature gaps.")
else:
    score_lines.append("  VERDICT: 🔴 NOT READY — major issues remain.")
w("ml_readiness_score.txt", "\n".join(score_lines))
print(f"[8/8] ML Readiness Score: {total_score:.1f}/100 ✓")


# ── Final Training Readiness Assessment ──
assess_lines = [
    "=" * 60,
    "FINAL TRAINING READINESS ASSESSMENT",
    "=" * 60,
    "",
    "DATASET SUMMARY",
    f"  Source          : disease_symptoms_cleaned.csv",
    f"  Output          : ml_training_dataset.csv",
    f"  Original cols   : {len(df.columns)}",
    f"  Training cols   : {len(ml_df.columns)}  ({len(ml_df.columns)-1} features + 1 target)",
    f"  Rows            : {len(ml_df)}",
    f"  Classes         : {n_classes}",
    "",
    "IMPROVEMENTS vs. Phase 1",
    f"  Columns removed : {len(df.columns) - len(ml_df.columns)}",
    f"  Sparse cols fixed: {len(FULLY_EMPTY) + len(OVER_80_MISS) + len(CONSTANT_COLS)} fully useless cols removed",
    f"  Leakage cols     : {len(LEAKAGE_DEFINITE) + len(LEAKAGE_LIKELY)} leakage-risk cols removed",
    f"  Missing values   : imputed (median for numeric, 'Unknown' for categorical)",
    f"  Blood Pressure   : parsed into BP_Systolic + BP_Diastolic",
    f"  ML Readiness     : 0/100 → {total_score:.1f}/100",
    "",
    "REMAINING RISKS",
    f"  • Class imbalance ratio: {imb:.1f}x  (mitigate with class_weight or down-sampling)",
    f"  • {len(under_rep)} classes have <200 samples",
    f"  • 57 of 57 diseases have only 1‑2 unique symptoms (dataset is symptom-sparse)",
    "",
    "NEXT STEPS (when approved)",
    "  1. Apply ordinal encoding to Duration, Severity, Frequency, Acute_Chronic, Age_Group",
    "  2. One-hot encode low-cardinality categoricals (Gender, Red_Flag, Smoking_Status)",
    "  3. Target-encode high-cardinality categoricals (Symptom, Organ, Exact_Location, Time_Pattern)",
    "  4. StandardScale all numeric features",
    "  5. Split into train/val/test (70/15/15) with stratification",
    "  6. Train baseline model with class_weight='balanced'",
    "  7. Evaluate and iterate",
]
w("training_readiness_assessment.txt", "\n".join(assess_lines))
print("[✓] Training Readiness Assessment ✓")
print(f"\nAll reports saved to: {OUT_DIR}")
print(f"Training dataset    : {OUT_CSV}")
