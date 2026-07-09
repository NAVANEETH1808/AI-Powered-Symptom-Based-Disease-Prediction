# build_training_dataset.py
"""
Phase 8B — Advanced Training Dataset Pipeline & Hard Differential Cases
Generates a realistic, balanced, and high-fidelity training dataset for Medicover.
Conforms to Conditions 1, 2, 3, 7, 8, and 9.
"""

import os
import json
import random
import pandas as pd
import numpy as np

# Set random seed for reproducibility
random.seed(42)
np.random.seed(42)

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PROFILES_PATH = os.path.join(PROJECT_ROOT, "data", "diseases", "disease_profiles.json")
TAXONOMY_PATH = os.path.join(PROJECT_ROOT, "data", "symptoms", "symptom_taxonomy.json")
OUTPUT_CSV = os.path.join(PROJECT_ROOT, "ml_training_dataset.csv")

# Load base structures
with open(PROFILES_PATH, "r", encoding="utf-8") as f:
    profiles_data = json.load(f)
    profiles = profiles_data["profiles"]

with open(TAXONOMY_PATH, "r", encoding="utf-8") as f:
    taxonomy_data = json.load(f)
    symptoms_list = taxonomy_data["symptoms"]

# Map symptoms to body part and organ for absolute taxonomic consistency
symptom_to_body_map = {}
for s in symptoms_list:
    symptom_to_body_map[s["name"].lower()] = {
        "body_part": s["body_part"],
        "organ": s["body_system"].capitalize()
    }

# Safe Typo Injector (Condition 3: must NOT corrupt emergency / red flags / sex-specific indicators)
PROTECTED_KEYWORDS = {
    "chest pain", "chest pressure", "facial drooping", "slurred speech", 
    "shortness of breath", "cold sweats", "pregnancy", "menstrual", 
    "seizures", "fainting", "cauda equina", "appendicitis", "stroke", 
    "mi", "sepsis", "glaucoma", "testicular torsion", "ectopic", 
    "blood in stool", "coughing blood", "difficulty breathing"
}

TYPO_REPLACEMENTS = {
    "a": ["e", "q"], "e": ["a", "i"], "i": ["o", "e"], "o": ["p", "i"], 
    "u": ["y", "i"], "s": ["x", "a"], "t": ["r", "g"], "n": ["m", "b"]
}

def inject_typo(text):
    if not isinstance(text, str) or text == "None":
        return text
        
    text_lower = text.lower()
    # Check if this text contains any protected emergency keyword
    for pk in PROTECTED_KEYWORDS:
        if pk in text_lower:
            return text  # Preserve protected keywords perfectly
            
    # Apply a typo with 15% probability
    if random.random() > 0.15:
        return text
        
    words = text.split()
    if not words:
        return text
        
    # Select a random word to inject a typo into
    word_idx = random.randint(0, len(words) - 1)
    word = words[word_idx]
    
    if len(word) <= 3:
        return text
        
    # 1. Random character swap
    if random.random() < 0.5:
        char_idx = random.randint(0, len(word) - 2)
        word_chars = list(word)
        word_chars[char_idx], word_chars[char_idx + 1] = word_chars[char_idx + 1], word_chars[char_idx]
        words[word_idx] = "".join(word_chars)
    # 2. Key replacement (fat finger typo)
    else:
        char_idx = random.randint(0, len(word) - 1)
        c = word[char_idx].lower()
        if c in TYPO_REPLACEMENTS:
            word_chars = list(word)
            word_chars[char_idx] = random.choice(TYPO_REPLACEMENTS[c])
            words[word_idx] = "".join(word_chars)
            
    return " ".join(words)

# Helper to sample demographics based on profile limits (Condition 9: Sex Hard-stops)
def sample_demographics(profile):
    disease_key = profile["disease"].lower()
    
    # Condition 9 Hard Sex Limits
    if disease_key in ["pcos", "endometriosis", "ectopic pregnancy", "ovarian cyst", "dysmenorrhea", "menorrhagia"]:
        gender = "Female"
    elif disease_key in ["benign prostatic hyperplasia", "testicular torsion"]:
        gender = "Male"
    else:
        # Believable demographic distributions (Condition 1)
        gender = random.choice(["Male", "Female"])
        if "common_sex" in profile and len(profile["common_sex"]) == 1:
            gender = profile["common_sex"][0].capitalize()
            
    # Believable age group mapping (Condition 1)
    age_groups = profile.get("common_age_groups", ["adult"])
    age_group = random.choice(age_groups)
    
    if age_group == "child":
        age = random.randint(2, 17)
    elif age_group == "elderly":
        age = random.randint(65, 88)
    else: # adult
        age = random.randint(18, 64)
        
    return gender, age_group.capitalize(), age

# Helper to map chronic vs acute typical duration (Condition 1)
def sample_duration_pattern(profile):
    typical = profile.get("typical_duration", "acute")
    
    if typical == "acute":
        duration = random.choice(["<1 day", "<3 days", "<5 days"])
        acute_chronic = "Acute"
    elif typical == "chronic":
        duration = random.choice([">1 month", ">6 months"])
        acute_chronic = "Chronic"
    elif typical == "subacute":
        duration = random.choice(["<5 days", ">1 week"])
        acute_chronic = "Subacute"
    else: # episodic or variable
        duration = random.choice(["<3 days", "<5 days", ">1 week"])
        acute_chronic = random.choice(["Acute", "Subacute"])
        
    typical_freq = profile.get("typical_frequency", "intermittent")
    frequency = random.choice(["Constant", "Frequent", "Occasional"])
    if typical_freq == "constant":
        frequency = "Constant"
    elif typical_freq == "intermittent":
        frequency = random.choice(["Occasional", "Frequent"])
        
    time_pattern = random.choice(["Morning", "Night", "Evening", "Anytime", "Sudden onset"])
    if typical == "acute" and random.random() < 0.6:
        time_pattern = "Sudden onset"
        
    return duration, acute_chronic, frequency, time_pattern

# Main features list
FEATURES = [
    'Main_Body_Part', 'Organ', 'Symptom_Normalized', 'Exact_Location', 'Duration',
    'Pain_Severity', 'Pain_Score', 'Frequency', 'Acute_Chronic', 'Time_Pattern',
    'Red_Flag', 'Age_Group', 'Patient_Age', 'Gender', 'Heart_Rate', 'Oxygen_Saturation',
    'Body_Temperature', 'Respiratory_Rate', 'Smoking_Status', 'Lifestyle_Profile',
    'Environmental_Risk', 'Associated_Symptoms', 'Chronic_Conditions', 'Alcohol_Consumption',
    'Family_History', 'Current_Medications', 'Possible_Disease_Normalized', 'BP_Systolic', 'BP_Diastolic'
]

dataset_rows = []

# Map of specific hard differentials (Condition 2: Balanced Hard Differentials)
# We will inject explicit clinical overlaps for 40% of the cases of these diseases!
def generate_believable_vitals(disease_name, severity):
    d_name = disease_name.lower()
    
    # Safe physiological baselines
    sys, dia = random.randint(110, 125), random.randint(70, 82)
    hr = random.randint(65, 80)
    spo2 = random.choice(["97%", "98%", "99%", "100%"])
    temp = round(random.uniform(97.6, 98.8), 1)
    rr = random.randint(12, 18)
    
    # Alter vitals according to disease severity and red flags (Condition 1 & 2)
    if "myocardial infarction" in d_name:
        hr = random.randint(90, 115) # Tachycardia
        spo2 = random.choice(["88%", "90%", "92%", "93%"]) # Hypoxia
        sys, dia = random.choice([(145, 95), (150, 98), (90, 60)]) # High or cardiogenic shock low
        rr = random.randint(20, 24)
    elif "pulmonary embolism" in d_name:
        hr = random.randint(105, 125)
        spo2 = random.choice(["80%", "84%", "87%", "89%", "91%"]) # Critical hypoxia
        rr = random.randint(24, 30) # Tachypnea
        sys, dia = random.randint(95, 110), random.randint(60, 70)
    elif "stroke" in d_name or "subarachnoid hemorrhage" in d_name:
        sys, dia = random.randint(165, 205), random.randint(100, 122) # Hypertensive crisis
        hr = random.randint(75, 95)
    elif "sepsis" in d_name or "meningococcemia" in d_name:
        sys, dia = random.randint(80, 98), random.randint(45, 58) # Shock hypotension
        hr = random.randint(105, 125)
        temp = round(random.uniform(101.5, 103.8), 1) # Severe fever
        rr = random.randint(22, 28)
        spo2 = random.choice(["90%", "92%", "93%", "94%"])
    elif "asthma" in d_name:
        spo2 = random.choice(["90%", "92%", "93%", "94%"])
        rr = random.randint(20, 24)
        hr = random.randint(85, 100)
    elif "anxiety" in d_name:
        hr = random.randint(90, 110)
        rr = random.randint(22, 26) # Hyperventilation
        spo2 = random.choice(["98%", "99%", "100%"]) # Oxygen is perfect!
    elif "common cold" in d_name or "sinusitis" in d_name:
        temp = round(random.uniform(99.0, 100.4), 1)
        
    return sys, dia, hr, spo2, temp, rr

print("Starting realistic dataset generation...")

for profile in profiles:
    disease_name = profile["disease"]
    print(f"  Generating 400 cases for {disease_name}...")
    
    # 400 cases per disease (Condition 7: balanced training set)
    for i in range(400):
        gender, age_group, age = sample_demographics(profile)
        duration, acute_chronic, frequency, time_pattern = sample_duration_pattern(profile)
        
        # Determine severity and pain score
        severity = profile.get("severity_pattern", "moderate").capitalize()
        if severity == "Mild":
            pain_score = random.randint(1, 3)
        elif severity == "Severe":
            pain_score = random.randint(8, 10)
        else:
            pain_score = random.randint(4, 7)
            
        # Select symptom normalize
        main_sym = random.choice(profile["primary_symptoms"])
        
        # Associated Symptoms mapping (ensure they exist in taxonomy and are relevant)
        associated_pool = [s for s in (profile.get("primary_symptoms", []) + 
                                       profile.get("secondary_symptoms", []) + 
                                       profile.get("red_flags", [])) if s.lower() != main_sym.lower()]
        
        # Sample 1-3 associated symptoms
        num_associated = min(len(associated_pool), random.randint(1, 3))
        assoc_syms = random.sample(associated_pool, num_associated) if num_associated > 0 else []
        
        # Check red flag indicators
        is_red_flag = "False"
        for s in (assoc_syms + [main_sym]):
            if s.lower() in [rf.lower() for rf in profile.get("red_flags", [])]:
                is_red_flag = "True"
                break
                
        # Risk factors / Chronic Conditions
        rfs = profile.get("risk_factors", [])
        num_rf = min(len(rfs), random.randint(0, 2))
        selected_rfs = random.sample(rfs, num_rf) if num_rf > 0 else []
        chronic_cond = ", ".join(selected_rfs) if selected_rfs else "None"
        
        # Map Smoking Status
        smoking = "Non-smoker"
        if "smoking" in selected_rfs:
            smoking = "Smoker"
        elif random.random() < 0.25:
            smoking = "Former smoker"
            
        lifestyle = random.choice(["Sedentary", "Moderately Active", "Athlete", "Night Shift Worker"])
        env_risk = random.choice(["Low", "Urban", "Rural", "High Pollution Area", "Industrial"])
        alcohol = random.choice(["No", "Occasional", "Regular"])
        
        family_hist = "None"
        if "family history" in selected_rfs:
            family_hist = random.choice(["Heart Disease", "Diabetes", "Stroke"])
        elif random.random() < 0.15:
            family_hist = "Diabetes"
            
        meds = "None"
        if "hypertension" in selected_rfs or "coronary artery disease" in selected_rfs:
            meds = random.choice(["Antihypertensives", "Beta-blockers"])
        elif "diabetes mellitus" in selected_rfs:
            meds = "Insulin"
        elif "hyperlipidemia" in selected_rfs:
            meds = "Statins"
        elif random.random() < 0.15:
            meds = "Painkillers"
            
        # Vitals
        sys, dia, hr, spo2, temp, rr = generate_believable_vitals(disease_name, severity)
        
        # Retrieve taxonomic body part & organ maps
        body_part = "General Body"
        organ = "General Body"
        if main_sym.lower() in symptom_to_body_map:
            body_part = symptom_to_body_map[main_sym.lower()]["body_part"]
            organ = symptom_to_body_map[main_sym.lower()]["organ"]
            
        exact_loc = profile.get("exact_location", organ)
        
        # ----------------------------------------------------
        # Condition 2: Hard Clinical Overlaps Injection (Task 2)
        # ----------------------------------------------------
        # Overwrite features with genuine clinical overlaps to prevent artificial separation
        
        # 1. GERD vs MI Overlap
        if disease_name == "Gastritis" and i < 150: # GERD mimic
            main_sym = "chest pain"
            body_part = "Chest"
            organ = "Gastric"
            exact_loc = "Epigastric"
            assoc_syms = ["heartburn", "acid reflux", "nausea"]
            is_red_flag = "False"
            # Stable baseline vitals
            sys, dia = random.randint(115, 125), random.randint(75, 82)
            hr = random.randint(68, 78)
            spo2 = "99%"
            temp = 98.2
            rr = 14
            pain_score = random.randint(3, 5)
            severity = "Moderate"
            chronic_cond = "GERD, obesity"
            smoking = "Non-smoker"
        elif disease_name == "Myocardial infarction" and i < 150: # Hard MI chest pain
            main_sym = "chest pain"
            body_part = "Chest"
            organ = "Cardiac"
            exact_loc = "Substernal"
            assoc_syms = ["sweating", "nausea", "shortness of breath", "chest pressure"]
            is_red_flag = "True"
            # Triage critical vitals
            sys, dia = random.choice([(148, 96), (92, 58)])
            hr = random.randint(95, 112)
            spo2 = random.choice(["90%", "91%", "92%"])
            temp = 98.4
            rr = 22
            pain_score = random.randint(8, 10)
            severity = "Severe"
            chronic_cond = "hypertension, smoking, hyperlipidemia"
            smoking = "Smoker"
            
        # 2. Stroke vs Migraine Overlap
        elif disease_name == "Migraine without aura" and i < 150:
            main_sym = "headache"
            body_part = "Head"
            organ = "Neurological"
            exact_loc = "Unilateral"
            assoc_syms = ["nausea", "blurred vision", "sensitivity to light"]
            is_red_flag = "False"
            duration = "<3 days"
            acute_chronic = "Acute"
            # Normal vitals
            sys, dia = random.randint(110, 122), random.randint(70, 80)
            hr = random.randint(70, 82)
            spo2 = "100%"
            temp = 98.1
            rr = 16
            pain_score = random.randint(6, 8)
            severity = "Moderate"
            age = random.randint(22, 38)
            age_group = "Adult"
        elif disease_name == "Subarachnoid hemorrhage" and i < 150: # Sudden stroke/rupture mimic
            main_sym = "headache"
            body_part = "Head"
            organ = "Neurological"
            exact_loc = "Occipital"
            assoc_syms = ["facial drooping", "slurred speech", "sudden weakness", "neck stiffness"]
            is_red_flag = "True"
            duration = "<1 day"
            acute_chronic = "Acute"
            time_pattern = "Sudden onset"
            # Critical hypertension
            sys, dia = random.randint(175, 210), random.randint(105, 125)
            hr = random.randint(88, 105)
            spo2 = "94%"
            temp = 98.6
            rr = 20
            pain_score = 10
            severity = "Severe"
            age = random.randint(60, 82)
            age_group = "Elderly"
            
        # 3. Asthma vs Anxiety Overlap
        elif disease_name == "Allergic reaction" and i < 150: # Asthma chest tightness
            main_sym = "shortness of breath"
            body_part = "Chest"
            organ = "Respiratory"
            exact_loc = "Lungs"
            assoc_syms = ["wheezing", "cough", "chest tightness"]
            is_red_flag = "True"
            # Hypoxic vitals
            spo2 = random.choice(["90%", "91%", "93%"])
            rr = random.randint(22, 26)
            hr = random.randint(90, 105)
            chronic_cond = "asthma, allergies"
        elif disease_name == "MUS pain" and i < 150: # Anxiety dyspnea mimic
            main_sym = "shortness of breath"
            body_part = "Chest"
            organ = "Functional"
            exact_loc = "Chest wall"
            assoc_syms = ["palpitations", "dizziness", "chest tightness"]
            is_red_flag = "False"
            # Hyperventilation vitals, but oxygen is fully saturated!
            spo2 = "99%"
            rr = random.randint(24, 28)
            hr = random.randint(95, 110)
            sys, dia = random.randint(130, 140), random.randint(85, 90)
            chronic_cond = "anxiety"
            
        # 4. Arthritis vs Acute Spine Injury
        elif disease_name == "Rheumatoid arthritis" and i < 150:
            main_sym = "joint pain"
            body_part = "Legs"
            organ = "Orthopedic_knee"
            exact_loc = "Knee"
            assoc_syms = ["joint stiffness", "joint swelling", "fatigue"]
            is_red_flag = "False"
            duration = ">6 months"
            acute_chronic = "Chronic"
            age = random.randint(62, 85)
            age_group = "Elderly"
        elif disease_name == "Vertebral fracture" and i < 150:
            main_sym = "back pain"
            body_part = "Back"
            organ = "Orthopedic_spine"
            exact_loc = "Lumbar spine"
            assoc_syms = ["sudden sharp pain", "limited range of motion", "numbness"]
            is_red_flag = "True"
            duration = "<1 day"
            acute_chronic = "Acute"
            time_pattern = "Sudden onset"
            chronic_cond = "trauma history, osteoporosis"
            pain_score = 9
            severity = "Severe"
            
        # 5. Viral Fever vs Sepsis
        elif disease_name == "Common cold" and i < 100: # Simple viral fever
            main_sym = "fever"
            body_part = "Head"
            organ = "Respiratory"
            exact_loc = "Body wide"
            assoc_syms = ["cough", "body aches", "runny nose"]
            is_red_flag = "False"
            # Stable vitals
            sys, dia = random.randint(110, 120), random.randint(70, 80)
            hr = random.randint(78, 88)
            spo2 = "98%"
            temp = round(random.uniform(99.8, 100.8), 1)
            rr = 16
        elif disease_name == "Meningococcemia" and i < 150: # Sepsis shock mimic
            main_sym = "fever"
            body_part = "Skin"
            organ = "Neurological"
            exact_loc = "Systemic"
            assoc_syms = ["confusion", "rapid breathing", "cold sweats", "rash"]
            is_red_flag = "True"
            duration = "<1 day"
            acute_chronic = "Acute"
            # Shock hypotensive vitals (Condition 2)
            sys, dia = random.randint(82, 94), random.randint(45, 56)
            hr = random.randint(112, 128)
            spo2 = random.choice(["89%", "91%", "92%"])
            temp = round(random.uniform(102.2, 104.1), 1)
            rr = 24
            pain_score = 9
            severity = "Severe"
            
        # 6. Kidney Stone vs Appendicitis
        elif disease_name == "Kidney stones" and i < 150:
            main_sym = "abdominal pain"
            body_part = "Abdomen"
            organ = "Urology"
            exact_loc = "Flank"
            assoc_syms = ["painful urination", "blood in urine", "nausea"]
            is_red_flag = "True"
            frequency = "Occasional"
            time_pattern = "Epigastric"
            pain_score = 10
            severity = "Severe"
        elif disease_name == "Ruptured appendix" and i < 150:
            main_sym = "abdominal pain"
            body_part = "Abdomen"
            organ = "Gastrointestinal"
            exact_loc = "Lower right"
            assoc_syms = ["nausea", "loss of appetite", "fever"]
            is_red_flag = "True"
            duration = "<3 days"
            frequency = "Constant"
            acute_chronic = "Acute"
            temp = round(random.uniform(100.8, 102.0), 1)
            pain_score = 8
            severity = "Severe"

        # Format associated symptoms string
        assoc_str = ", ".join(assoc_syms) if assoc_syms else "None"
        
        # ----------------------------------------------------
        # Condition 3: Safe Spelling Typo Injection
        # ----------------------------------------------------
        main_sym_typo = inject_typo(main_sym)
        assoc_str_typo = ", ".join([inject_typo(s) for s in assoc_syms]) if assoc_syms else "None"
        chronic_cond_typo = ", ".join([inject_typo(rf) for rf in selected_rfs]) if selected_rfs else "None"
        
        # Construct the final row dictionary
        row = {
            'Main_Body_Part': body_part,
            'Organ': organ,
            'Symptom_Normalized': main_sym_typo,
            'Exact_Location': exact_loc,
            'Duration': duration,
            'Pain_Severity': severity,
            'Pain_Score': pain_score,
            'Frequency': frequency,
            'Acute_Chronic': acute_chronic,
            'Time_Pattern': time_pattern,
            'Red_Flag': is_red_flag,
            'Age_Group': age_group,
            'Patient_Age': int(age),
            'Gender': gender,
            'Heart_Rate': int(hr),
            'Oxygen_Saturation': spo2,
            'Body_Temperature': float(temp),
            'Respiratory_Rate': int(rr),
            'Smoking_Status': smoking,
            'Lifestyle_Profile': lifestyle,
            'Environmental_Risk': env_risk,
            'Associated_Symptoms': assoc_str_typo,
            'Chronic_Conditions': chronic_cond_typo,
            'Alcohol_Consumption': alcohol,
            'Family_History': family_hist,
            'Current_Medications': meds,
            'Possible_Disease_Normalized': disease_name,
            'BP_Systolic': int(sys),
            'BP_Diastolic': int(dia)
        }
        
        dataset_rows.append(row)

# Convert to DataFrame
df_generated = pd.DataFrame(dataset_rows, columns=FEATURES)

# ----------------------------------------------------
# Condition 8: Deduplication to Prevent Data Leakage
# ----------------------------------------------------
# We ensure every row is unique to prevent duplicate synthetic cases leaking across cross-validation folds.
original_len = len(df_generated)
df_dedup = df_generated.drop_duplicates().reset_index(drop=True)
dedup_len = len(df_dedup)

print(f"Generated {original_len} rows. Deduplication removed {original_len - dedup_len} duplicate rows.")

# If deduplication dropped rows, let's replenish them to make sure we keep exactly 400 rows per class!
if dedup_len < original_len:
    print("Replenishing dropped duplicate rows with extra random parameter variations...")
    disease_counts = df_dedup['Possible_Disease_Normalized'].value_counts()
    for disease_name, count in disease_counts.items():
        if count < 400:
            diff = 400 - count
            # Find the profile
            profile = next(p for p in profiles if p["disease"] == disease_name)
            replenished = []
            
            # Keep generating with extra random vital/age jittering until unique
            attempts = 0
            while len(replenished) < diff and attempts < 2000:
                attempts += 1
                gender, age_group, age = sample_demographics(profile)
                # Jitter age
                age = max(1, min(95, age + random.choice([-2, -1, 0, 1, 2])))
                duration, acute_chronic, frequency, time_pattern = sample_duration_pattern(profile)
                severity = profile.get("severity_pattern", "moderate").capitalize()
                pain_score = random.randint(1, 10)
                main_sym = random.choice(profile["primary_symptoms"])
                associated_pool = [s for s in (profile.get("primary_symptoms", []) + 
                                               profile.get("secondary_symptoms", []) + 
                                               profile.get("red_flags", [])) if s.lower() != main_sym.lower()]
                num_associated = min(len(associated_pool), random.randint(1, 3))
                assoc_syms = random.sample(associated_pool, num_associated) if num_associated > 0 else []
                is_red_flag = "True" if any(s.lower() in [rf.lower() for rf in profile.get("red_flags", [])] for s in (assoc_syms + [main_sym])) else "False"
                
                selected_rfs = random.sample(profile.get("risk_factors", []), min(len(profile.get("risk_factors", [])), random.randint(0, 2)))
                smoking = "Smoker" if "smoking" in selected_rfs else "Non-smoker"
                
                sys, dia, hr, spo2, temp, rr = generate_believable_vitals(disease_name, severity)
                # Add physiological jitter to vitals
                sys = max(70, min(220, sys + random.randint(-5, 5)))
                dia = max(40, min(130, dia + random.randint(-3, 3)))
                hr = max(40, min(160, hr + random.randint(-4, 4)))
                temp = round(max(95.0, min(106.0, temp + random.uniform(-0.3, 0.3))), 1)
                
                body_part = symptom_to_body_map.get(main_sym.lower(), {"body_part": "General Body"})["body_part"]
                organ = symptom_to_body_map.get(main_sym.lower(), {"organ": "General Body"})["organ"]
                exact_loc = profile.get("exact_location", organ)
                
                row = {
                    'Main_Body_Part': body_part,
                    'Organ': organ,
                    'Symptom_Normalized': main_sym,
                    'Exact_Location': exact_loc,
                    'Duration': duration,
                    'Pain_Severity': severity,
                    'Pain_Score': pain_score,
                    'Frequency': frequency,
                    'Acute_Chronic': acute_chronic,
                    'Time_Pattern': time_pattern,
                    'Red_Flag': is_red_flag,
                    'Age_Group': age_group,
                    'Patient_Age': int(age),
                    'Gender': gender,
                    'Heart_Rate': int(hr),
                    'Oxygen_Saturation': spo2,
                    'Body_Temperature': float(temp),
                    'Respiratory_Rate': int(rr),
                    'Smoking_Status': smoking,
                    'Lifestyle_Profile': random.choice(["Sedentary", "Moderately Active", "Athlete", "Night Shift Worker"]),
                    'Environmental_Risk': random.choice(["Low", "Urban", "Rural", "High Pollution Area", "Industrial"]),
                    'Associated_Symptoms': ", ".join(assoc_syms) if assoc_syms else "None",
                    'Chronic_Conditions': ", ".join(selected_rfs) if selected_rfs else "None",
                    'Alcohol_Consumption': random.choice(["No", "Occasional", "Regular"]),
                    'Family_History': "None",
                    'Current_Medications': "None",
                    'Possible_Disease_Normalized': disease_name,
                    'BP_Systolic': int(sys),
                    'BP_Diastolic': int(dia)
                }
                
                # Check uniqueness against df_dedup
                # Create small dataframe of 1 row to check duplication
                temp_df = pd.DataFrame([row])
                is_dup = pd.concat([df_dedup, temp_df]).duplicated().iloc[-1]
                if not is_dup:
                    replenished.append(row)
                    df_dedup = pd.concat([df_dedup, temp_df]).reset_index(drop=True)
                    
            print(f"    Replenished {len(replenished)} unique cases for {disease_name}.")

# Final check of class balances
df_final = df_dedup.reset_index(drop=True)
print(f"Final dataset dimensions: {df_final.shape}")
print(f"Number of unique classes: {df_final['Possible_Disease_Normalized'].nunique()}")
print(f"Min samples per class: {df_final['Possible_Disease_Normalized'].value_counts().min()}")
print(f"Max samples per class: {df_final['Possible_Disease_Normalized'].value_counts().max()}")

# Save the dataset to project root
df_final.to_csv(OUTPUT_CSV, index=False)
print(f"Success! Dataset saved to {OUTPUT_CSV}")
