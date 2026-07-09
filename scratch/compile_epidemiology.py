import json
import os

# Unique 64 disease names from disease_profiles.json
diseases = [
    'Myocardial infarction', 'Stable angina', 'Unstable angina', 'Pulmonary embolism', 'Costochondritis',
    'Common cold', 'Allergic rhinitis', 'Sinusitis', 'Chronic sinusitis', 'Allergic reaction',
    'Migraine without aura', 'Migraine with aura', 'Tension headache', 'Subarachnoid hemorrhage', 'Meningococcemia',
    'Acute appendicitis', 'Appendicitis (early)', 'Ruptured appendix', 'Gastritis', 'Intestinal obstruction',
    'Diverticulitis', 'Cholestasis', 'Contact dermatitis', 'Eczema', 'Psoriasis', 'Scabies', 'Urticaria',
    'Dry skin', 'Stevens-Johnson syndrome', 'Polymorphic light eruption', 'Viral exanthem', 'Drug reaction',
    'Osteoarthritis', 'Rheumatoid arthritis', 'Septic arthritis', 'Meniscus tear', 'ACL tear', 'Bursitis',
    'Sciatica', 'Lumbar disc bulge', 'Vertebral fracture', 'Ankylosing spondylitis', 'Cauda equina syndrome',
    'Epidural abscess', 'Muscle strain', 'Postural strain', 'PCOS', 'Endometriosis', 'Ectopic pregnancy',
    'Ovarian cyst', 'Uterine fibroids', 'Pelvic inflammatory disease', 'Urinary tract infection', 'Kidney stones',
    'Benign prostatic hyperplasia', 'Testicular torsion', 'Diabetes mellitus', 'Hypothyroidism', 'Hyperthyroidism',
    'Otitis media', 'Tonsillitis', 'Acute glaucoma', 'Retinal detachment', 'Optic neuritis'
]

# Classification of prevalences and commonality weights (Condition 8)
common_diseases = {
    'Common cold', 'Allergic rhinitis', 'Tension headache', 'Gastritis', 'Eczema', 'Dry skin',
    'Osteoarthritis', 'Muscle strain', 'Postural strain', 'Urinary tract infection', 'Diabetes mellitus'
}

moderate_diseases = {
    'Stable angina', 'Unstable angina', 'Sinusitis', 'Chronic sinusitis', 'Migraine without aura',
    'Migraine with aura', 'Appendicitis (early)', 'PCOS', 'Endometriosis', 'Ovarian cyst',
    'Uterine fibroids', 'Pelvic inflammatory disease', 'Benign prostatic hyperplasia', 'Hypothyroidism',
    'Hyperthyroidism', 'Otitis media', 'Tonsillitis', 'Sciatica', 'Lumbar disc bulge', 'Bursitis',
    'Meniscus tear', 'ACL tear', 'Kidney stones', 'Allergic reaction'
}

# High False Positive Risk diseases (overlap heavily with benign/general complaints - Condition 2)
high_fp_diseases = {
    'Myocardial infarction', 'Unstable angina', 'Subarachnoid hemorrhage', 'Cauda equina syndrome',
    'Ectopic pregnancy', 'Ruptured appendix', 'Testicular torsion', 'Acute glaucoma', 'Epidural abscess'
}

profiles = []
for d in diseases:
    key = d.lower()
    
    # 1. Base prevalence and commonality weight coefficient
    if d in common_diseases:
        prevalence = "common"
        commonality_weight = 0.90
        false_positive_risk = "low"
    elif d in moderate_diseases:
        prevalence = "moderate"
        commonality_weight = 0.55
        false_positive_risk = "medium"
    else:
        prevalence = "rare"
        commonality_weight = 0.08
        false_positive_risk = "high" if d in high_fp_diseases else "low"
        
    # 2. Medically plausible demographic age prevalence spreads
    if d in ['Osteoarthritis', 'Benign prostatic hyperplasia', 'Cataract', 'Chronic disease', 'Vertebral fracture', 'Acute glaucoma', 'Retinal detachment']:
        age_prevalence = {"child": 0.00, "adult": 0.20, "elderly": 0.80}
    elif d in ['Common cold', 'Otitis media', 'Tonsillitis', 'Viral exanthem']:
        age_prevalence = {"child": 0.60, "adult": 0.30, "elderly": 0.10}
    else:
        age_prevalence = {"child": 0.10, "adult": 0.65, "elderly": 0.25}
        
    # 3. Medically plausible sex prevalence spreads
    if d in ['PCOS', 'Endometriosis', 'Ectopic pregnancy', 'Ovarian cyst', 'Uterine fibroids', 'Pelvic inflammatory disease']:
        sex_prevalence = {"male": 0.00, "female": 1.00}
    elif d in ['Benign prostatic hyperplasia', 'Testicular torsion']:
        sex_prevalence = {"male": 1.00, "female": 0.00}
    elif d in ['Myocardial infarction', 'Stable angina', 'Unstable angina', 'Ankylosing spondylitis']:
        sex_prevalence = {"male": 0.65, "female": 0.35}
    elif d in ['Hypothyroidism', 'Rheumatoid arthritis', 'Migraine without aura', 'Migraine with aura']:
        sex_prevalence = {"male": 0.25, "female": 0.75}
    else:
        sex_prevalence = {"male": 0.50, "female": 0.50}
        
    # 4. Standard risk factor prevalences
    risk_prevalence = {}
    if d in ['Myocardial infarction', 'Stable angina', 'Unstable angina', 'Pulmonary embolism']:
        risk_prevalence = {"smoking": 0.80, "hypertension": 0.85, "diabetes mellitus": 0.70, "coronary artery disease": 0.90}
    elif d in ['PCOS']:
        risk_prevalence = {"obesity": 0.75, "insulin resistance": 0.80}
    elif d in ['Eczema', 'Allergic rhinitis', 'Allergic reaction']:
        risk_prevalence = {"family history of allergies": 0.70}
    elif d in ['Osteoarthritis']:
        risk_prevalence = {"obesity": 0.60, "aging": 0.90}
    elif d in ['Sciatica', 'Lumbar disc bulge']:
        risk_prevalence = {"obesity": 0.50, "heavy manual labor": 0.70}
    elif d in ['Vertebral fracture']:
        risk_prevalence = {"osteoporosis": 0.90}
    elif d in ['Diabetes mellitus']:
        risk_prevalence = {"obesity": 0.80, "family history": 0.60}
        
    # Seasonality
    if d in ['Common cold', 'Sinusitis', 'Otitis media']:
        seasonality = "winter"
    elif d in ['Allergic rhinitis', 'Polymorphic light eruption']:
        seasonality = "spring/summer"
    else:
        seasonality = None
        
    profiles.append({
        "disease": d,
        "prevalence": prevalence,
        "age_prevalence": age_prevalence,
        "sex_prevalence": sex_prevalence,
        "risk_prevalence": risk_prevalence,
        "seasonality": seasonality,
        "commonality_weight": commonality_weight,
        "false_positive_risk": false_positive_risk
    })

# Write to file
os.makedirs('data/diseases', exist_ok=True)
with open('data/diseases/epidemiology_profiles.json', 'w', encoding='utf-8') as f:
    json.dump({"_meta": {"version": "1.0.0", "total_profiles": len(profiles)}, "profiles": profiles}, f, indent=2, ensure_ascii=False)

print(f"[OK] Successfully compiled {len(profiles)} epidemiology profiles into data/diseases/epidemiology_profiles.json.")
