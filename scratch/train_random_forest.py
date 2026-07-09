# train_random_forest.py
"""
Phase 3 – First ML model training (RandomForest).

* Loads the ML‑ready CSV generated in Phase 2.
* Encodes categorical columns with a safe ColumnTransformer (One‑Hot for low‑cardinality, Ordinal for the rest).
* Splits data (stratified 80/20).
* Trains RandomForestClassifier(class_weight='balanced').
* Evaluates: top‑1 accuracy, top‑3 accuracy, confusion matrix, classification report, feature importance.
* Saves the trained pipeline as a pickle (ml_random_forest.pkl).
* Writes a human‑readable evaluation report to `scratch/reports/phase3/ml_evaluation_report.txt`.

No backend, API, or frontend code is touched – the script is completely isolated.
"""

import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    classification_report,
)
import joblib

# ---------------------------------------------------------------------------
# Paths
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_PATH = os.path.join(PROJECT_ROOT, "ml_training_dataset.csv")
OUT_MODEL = os.path.join(PROJECT_ROOT, "ml_random_forest.pkl")
REPORT_DIR = os.path.join(PROJECT_ROOT, "scratch", "reports", "phase3")
os.makedirs(REPORT_DIR, exist_ok=True)
REPORT_PATH = os.path.join(REPORT_DIR, "ml_evaluation_report.txt")

# ---------------------------------------------------------------------------
# Load data
print("Loading dataset …")
df = pd.read_csv(DATA_PATH)
TARGET = "Possible_Disease_Normalized"
X = df.drop(columns=[TARGET])
y = df[TARGET]

# Identify categorical vs numeric columns (object dtype -> categorical)
cat_cols = X.select_dtypes(include=["object", "string"]).columns.tolist()
num_cols = X.select_dtypes(exclude=["object", "string"]).columns.tolist()

# ---------------------------------------------------------------------------
# Encoding strategy
#   * Low‑cardinality (<=10 uniq) -> OneHotEncoder
#   * Higher cardinality -> OrdinalEncoder (still safe, deterministic)
low_card = [c for c in cat_cols if X[c].nunique() <= 10]
high_card = [c for c in cat_cols if c not in low_card]

preprocess = ColumnTransformer(
    transformers=[
        ("low_onehot", OneHotEncoder(handle_unknown="ignore"), low_card),
        ("high_ord", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1), high_card),
        ("num", "passthrough", num_cols),
    ]
)

# ---------------------------------------------------------------------------
# Train / test split (stratified)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42, stratify=y
)

# ---------------------------------------------------------------------------
# Model pipeline
rf = RandomForestClassifier(
    n_estimators=300,
    random_state=42,
    n_jobs=-1,
    class_weight="balanced",
    max_depth=None,
)
pipe = Pipeline([("preprocess", preprocess), ("rf", rf)])

print("Training RandomForest …")
pipe.fit(X_train, y_train)

# Save model
joblib.dump(pipe, OUT_MODEL)
print(f"Model saved to {OUT_MODEL}")

# ---------------------------------------------------------------------------
# Evaluation
print("Evaluating …")
proba = pipe.predict_proba(X_test)
y_pred = pipe.predict(X_test)

# Top‑1 accuracy
top1 = accuracy_score(y_test, y_pred)

# Top‑3 accuracy
top3 = np.mean([
    y_test.iloc[i] in pipe.classes_[np.argsort(proba[i])[::-1][:3]]
    for i in range(len(y_test))
])

conf_mat = confusion_matrix(y_test, y_pred, labels=pipe.classes_)
class_report = classification_report(y_test, y_pred, output_dict=True)

# Feature importance – map back to transformed feature names
rf_feature_importance = rf.feature_importances_
# Get feature names after ColumnTransformer
# sklearn >=1.0 provides get_feature_names_out
try:
    transformed_names = pipe.named_steps["preprocess"].get_feature_names_out()
except Exception:
    # fallback – approximate list
    transformed_names = []
    for name, trans, cols in pipe.named_steps["preprocess"].transformers_:
        if name == "num":
            transformed_names.extend(cols)
        else:
            # OneHot or Ordinal – use original column name (ordinal) or expanded names (onehot)
            if hasattr(trans, "get_feature_names_out"):
                transformed_names.extend(
                    [f"{name}__{c}" for c in trans.get_feature_names_out(cols)]
                )
            else:
                transformed_names.extend(cols)

# Pair importance with names (if length matches)
if len(transformed_names) == len(rf_feature_importance):
    importance_df = pd.DataFrame({"feature": transformed_names, "importance": rf_feature_importance})
    importance_df = importance_df.sort_values(by="importance", ascending=False).reset_index(drop=True)
else:
    # fallback – generic numeric index
    importance_df = pd.DataFrame({"feature": [f"f{i}" for i in range(len(rf_feature_importance))], "importance": rf_feature_importance})
    importance_df = importance_df.sort_values(by="importance", ascending=False).reset_index(drop=True)

# Failure cases – first 5 misclassifications
mis_idx = np.where(y_test != y_pred)[0][:5]
failure_cases = []
for i in mis_idx:
    row = X_test.iloc[i].to_dict()
    true = y_test.iloc[i]
    pred = y_pred[i]
    prob = dict(zip(pipe.classes_, proba[i]))
    failure_cases.append({"features": row, "true": true, "pred": pred, "probabilities": prob})

# ---------------------------------------------------------------------------
# Write report
with open(REPORT_PATH, "w", encoding="utf-8") as f:
    f.write("# ML Evaluation Report – RandomForest (Phase 3)\n\n")
    f.write(f"**Top‑1 accuracy** : {top1:.4f}\n")
    f.write(f"**Top‑3 accuracy** : {top3:.4f}\n\n")
    f.write("## Confusion Matrix (truncated)\n")
    # Write a small excerpt (first 10 classes)
    classes_to_show = pipe.classes_[:10]
    idx = [list(pipe.classes_).index(c) for c in classes_to_show]
    sub_cm = conf_mat[np.ix_(idx, idx)]
    f.write(pd.DataFrame(sub_cm, index=classes_to_show, columns=classes_to_show).to_string())
    f.write("\n\n")
    f.write("## Classification Report (summary)\n")
    # Show macro avg and weighted avg
    for metric in ["macro avg", "weighted avg"]:
        vals = class_report[metric]
        f.write(f"{metric}: precision={vals['precision']:.3f}, recall={vals['recall']:.3f}, f1-score={vals['f1-score']:.3f}\n")
    f.write("\n")
    f.write("## Top 10 Feature Importances\n")
    for _, row in importance_df.head(10).iterrows():
        f.write(f"{row['feature']}: {row['importance']:.4f}\n")
    f.write("\n")
    f.write("## Sample Failure Cases (first 5)\n")
    for idx, case in enumerate(failure_cases, 1):
        f.write(f"### Case {idx}\n")
        f.write(f"* True label   : {case['true']}\n")
        f.write(f"* Predicted    : {case['pred']}\n")
        f.write(f"* Probabilities (top 3) : " + ", ".join([f"{c}:{p:.3f}" for c, p in sorted(case['probabilities'].items(), key=lambda x: -x[1])[:3]]) + "\n")
        f.write("* Feature snapshot:\n")
        for k, v in list(case['features'].items())[:5]:
            f.write(f"  - {k}: {v}\n")
        f.write("\n")
    f.write("\n---\n")
    f.write("**Note:** Model saved as `ml_random_forest.pkl`. No deployment performed; this is a prototype for evaluation only.\n")

print(f"Evaluation report written to {REPORT_PATH}")
