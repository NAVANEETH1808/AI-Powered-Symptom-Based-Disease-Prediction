import pandas as pd

df = pd.read_csv("disease_symptoms.csv")
cols = ['Age_Group', 'Pain_Severity', 'Frequency', 'Duration']
for col in cols:
    if col in df.columns:
        print(f"Unique values for {col}:")
        print(df[col].dropna().unique()[:15])
    else:
        print(f"Column {col} not found")
