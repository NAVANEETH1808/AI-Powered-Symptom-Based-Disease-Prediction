import pandas as pd

try:
    df = pd.read_csv("disease_symptoms.csv")
    print(f"CSV Loaded. Shape: {df.shape}")
    print("Columns:", df.columns.tolist())
    print("Head:\n", df.head(2))
    
    # Test matching logic
    symptom_str = "fever, chills, headache"
    symptoms_list = [s.strip().lower() for s in symptom_str.split(",")]
    
    def count_matches(row):
        row_str = " ".join(map(str, row)).lower()
        return sum(1 for s in symptoms_list if s in row_str)

    df['match_score'] = df.apply(count_matches, axis=1)
    matches = df[df['match_score'] > 0].sort_values(by='match_score', ascending=False)
    diseases = matches.head(5).drop(columns=['match_score'], errors='ignore').fillna("").to_dict(orient="records")
    print("Matches Count:", len(diseases))
    print("Matches head:", diseases[:1])
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
