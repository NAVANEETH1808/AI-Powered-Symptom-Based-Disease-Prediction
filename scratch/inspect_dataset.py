import pandas as pd
df = pd.read_csv("disease_symptoms.csv")

print("ALL unique symptoms:")
print(df['Symptom'].unique())

print("\nALL unique diseases (57):")
for d in sorted(df['Possible_Disease'].unique()):
    print(f"  - {d}")

print("\nSpecialist column values:")
print(df['Specialist'].unique())

print("\nEmergency_Level values:")
print(df['Emergency_Level'].unique())

print("\nAge_Group values:")
print(df['Age_Group'].unique())

print("\nMain_Body_Part values:")
print(df['Main_Body_Part'].unique())

print("\nSample Associated_Symptoms:")
print(df['Associated_Symptoms'].dropna().unique()[:15])

print("\nSample Symptom_Combination:")
print(df['Symptom_Combination'].dropna().unique()[:15])

print("\nNLP_Synonyms sample:")
print(df['NLP_Synonyms'].dropna().unique()[:10])
