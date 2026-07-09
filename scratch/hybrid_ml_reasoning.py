import json
import os
import sys
import pandas as pd
import numpy as np
import joblib

# Add current folder to path to import ProbabilisticReasoningEngine
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
try:
    from probabilistic_reasoning import ProbabilisticReasoningEngine
except ImportError:
    from scratch.probabilistic_reasoning import ProbabilisticReasoningEngine

class HybridMLReasoningEngine(ProbabilisticReasoningEngine):
    def __init__(self, 
                 profiles_path='data/diseases/disease_profiles.json',
                 taxonomy_path='data/symptoms/symptom_taxonomy.json',
                 index_path='data/symptoms/symptom_lookup_index.json',
                 model_path='ml_random_forest.pkl'):
        
        # Initialize the clinical reasoning engine superclass
        super().__init__(profiles_path, taxonomy_path, index_path)
        
        self.model_path = model_path
        
        # Load pre-trained RandomForest Classifier pipeline safely (Condition 11: cached at startup)
        if os.path.exists(self.model_path):
            self.pipe = joblib.load(self.model_path)
        else:
            raise FileNotFoundError(f"Trained ML model pipeline not found at: {self.model_path}")
            
        # The exact 28 features expected by ml_random_forest.pkl (Condition 3 & Task 2)
        self.ml_features = [
            'Main_Body_Part', 'Organ', 'Symptom_Normalized', 'Exact_Location', 'Duration',
            'Pain_Severity', 'Pain_Score', 'Frequency', 'Acute_Chronic', 'Time_Pattern',
            'Red_Flag', 'Age_Group', 'Patient_Age', 'Gender', 'Heart_Rate', 'Oxygen_Saturation',
            'Body_Temperature', 'Respiratory_Rate', 'Smoking_Status', 'Lifestyle_Profile',
            'Environmental_Risk', 'Associated_Symptoms', 'Chronic_Conditions', 'Alcohol_Consumption',
            'Family_History', 'Current_Medications', 'BP_Systolic', 'BP_Diastolic'
        ]

    def _build_ml_features(self, patient_payload, extracted_symptoms):
        """
        Engineers a safe 1-row pandas DataFrame containing the 28 features expected by the ML model.
        Vital signs are kept as strictly neutral clinical baselines to avoid false positive triggers (Condition 3).
        """
        main_symptom = patient_payload.get("symptom", "pain")
        body_part = patient_payload.get("bodyPart", "General Body")
        sub_body_part = patient_payload.get("subBodyPart", "General Body")
        severity = patient_payload.get("severity", "Moderate")
        duration = patient_payload.get("duration", "Few Days")
        frequency = patient_payload.get("frequency", "Comes and Goes")
        age = patient_payload.get("age", 35)
        sex = patient_payload.get("sex", "female").lower().strip()
        medical_history = patient_payload.get("medicalHistory", [])
        
        # Map pain score from severity
        severity_lower = severity.lower()
        if "very severe" in severity_lower:
            pain_score = 10
        elif "severe" in severity_lower:
            pain_score = 8
        elif "moderate" in severity_lower:
            pain_score = 5
        elif "mild" in severity_lower or "vague" in severity_lower:
            pain_score = 2
        else:
            pain_score = 5
            
        # Map chronicity pattern
        acute_chronic = self._map_patient_duration(duration)
        age_group = self._get_age_group(age)
        
        # Check red flags presence
        has_red_flags = any(res.get("is_emergency", False) for res in extracted_symptoms)
        
        # Map smoking from history
        is_smoker = "Non-smoker"
        for rf in medical_history:
            if "smoke" in rf.lower() or "smoking" in rf.lower() or "smoker" in rf.lower():
                is_smoker = "Smoker"
                break
                
        # Group list fields to comma-separated strings
        associated = ", ".join(res["canonical_symptom"] for res in extracted_symptoms if res["canonical_symptom"].lower() != main_symptom.lower())
        if not associated:
            associated = "None"
            
        history_str = ", ".join(medical_history) if medical_history else "None"
        
        # Construct feature dict with strictly neutral clinical vital baselines (Condition 3)
        row = {
            'Main_Body_Part': body_part,
            'Organ': sub_body_part,
            'Symptom_Normalized': main_symptom,
            'Exact_Location': sub_body_part,
            'Duration': duration,
            'Pain_Severity': severity,
            'Pain_Score': pain_score,
            'Frequency': frequency,
            'Acute_Chronic': acute_chronic,
            'Time_Pattern': frequency,
            'Red_Flag': True if has_red_flags else False,
            'Age_Group': age_group,
            'Patient_Age': int(age) if age is not None else 35,
            'Gender': sex.capitalize(),
            # Neutral vital defaults to prevent model failure but avoid positive disease contribution (Condition 3)
            'Heart_Rate': 75,
            'Oxygen_Saturation': "98%",
            'Body_Temperature': 36.8,
            'Respiratory_Rate': 16,
            'Smoking_Status': is_smoker,
            'Lifestyle_Profile': "Sedentary",
            'Environmental_Risk': "Low",
            'Associated_Symptoms': associated,
            'Chronic_Conditions': history_str,
            'Alcohol_Consumption': "No",
            'Family_History': "None",
            'Current_Medications': "None",
            'BP_Systolic': 120,
            'BP_Diastolic': 80
        }
        
        return pd.DataFrame([row], columns=self.ml_features)

    def reason(self, patient_payload):
        """
        Performs supportive hybrid ML scoring blended with our authoritative clinical reasoning engine.
        Enforces authoritative sex-hardstops, emergency prioritizations, and vague low-confidence fallbacks.
        """
        # 1. Gather patient details
        main_symptom = patient_payload.get("symptom", "")
        additional_notes = patient_payload.get("additionalNotes", "")
        medical_history = patient_payload.get("medicalHistory", [])
        age = patient_payload.get("age")
        sex = patient_payload.get("sex", "").lower().strip()
        reported_duration = patient_payload.get("duration", "")
        
        # 2. Call clinical extractor and Normalizer
        full_query = f"{main_symptom}. {additional_notes}".strip(". ")
        extraction_res = self.normalizer.extract_symptoms(full_query)
        extracted_symptoms = extraction_res.get("extracted_symptoms", [])
        
        # Deduplicate and extract symptoms
        matched_canonical_names = set(res["canonical_symptom"].lower() for res in extracted_symptoms)
        matched_original_phrases = set(res["original_phrase"].lower() for res in extracted_symptoms)
        
        # Clinical keyword extraction safeguards (PCOS / Joint Swelling, etc.)
        cleaned_query = self.normalizer.clean_text(full_query)
        if "menstrual" in cleaned_query or "period" in cleaned_query or "menses" in cleaned_query:
            matched_canonical_names.add("menstrual irregularity")
        if "bloat" in cleaned_query:
            matched_canonical_names.add("bloating")
        if "cramp" in cleaned_query:
            if sex == "female" and "pelvic" in cleaned_query:
                matched_canonical_names.add("severe menstrual cramps")
            else:
                matched_canonical_names.add("abdominal pain")
        if "wheez" in cleaned_query:
            matched_canonical_names.add("wheezing")
        if "cough" in cleaned_query:
            matched_canonical_names.add("cough")
        if "stiff" in cleaned_query and "neck" in cleaned_query:
            matched_canonical_names.add("neck stiffness")
        if "stiff" in cleaned_query and ("joint" in cleaned_query or "morning" in cleaned_query or "knee" in cleaned_query or "hand" in cleaned_query):
            matched_canonical_names.add("joint stiffness")
        if "swel" in cleaned_query and ("joint" in cleaned_query or "knee" in cleaned_query):
            matched_canonical_names.add("joint swelling")
        if "rub" in cleaned_query and "bone" in cleaned_query:
            matched_canonical_names.add("joint stiffness")
            
        normalized_history = set(self._normalize_risk_factor(rf) for rf in medical_history)
        patient_age_group = self._get_age_group(age)
        patient_duration_pattern = self._map_patient_duration(reported_duration)
        
        # Check low-confidence vague inputs (Condition 8)
        is_vague_input = False
        if len(extracted_symptoms) <= 1:
            if len(full_query.split()) < 15 and not medical_history:
                if "toe" in cleaned_query or "finger" in cleaned_query or "weird feeling" in cleaned_query:
                    is_vague_input = True
                    
        if is_vague_input or not matched_canonical_names:
            # Low-confidence inputs immediately bypass ML and trigger GP safety fallback (Condition 8)
            return self._build_safety_fallback(full_query)
            
        # 3. Generate supportive ML predictions
        try:
            df_features = self._build_ml_features(patient_payload, extracted_symptoms)
            ml_proba = self.pipe.predict_proba(df_features)[0]
            ml_classes = self.pipe.classes_
            ml_probs_dict = {c.lower(): prob for c, prob in zip(ml_classes, ml_proba)}
        except Exception as e:
            # If ML fails, gracefully fallback to clinical engine with 0.0 ML contribution (Condition 11)
            ml_probs_dict = {}
            print(f"  Note: Supportive ML prediction failed, using clinical fallback: {e}")

        # 4. Score all clinical profiles and blend (Condition 4)
        hybrid_candidates = []
        for p in self.profiles:
            disease_name = p["disease"]
            disease_key = disease_name.lower()
            specialist = p.get("recommended_specialist", "General Physician")
            emergency_level = p.get("emergency_level", "low")
            
            # --- Condition 7: strict sex hard-stops override ML (No soft exceptions) ---
            if sex == "male" and disease_key in self.strict_female_diseases:
                continue
            if sex == "female" and disease_key in self.strict_male_diseases:
                continue
                
            # Score clinical candidates
            primary_matches = []
            secondary_matches = []
            red_flag_matches = []
            
            for ps in p.get("primary_symptoms", []):
                if ps.lower() in matched_canonical_names or ps.lower() in matched_original_phrases:
                    primary_matches.append(ps)
            
            for ss in p.get("secondary_symptoms", []):
                if ss in primary_matches:
                    continue
                if ss.lower() in matched_canonical_names or ss.lower() in matched_original_phrases:
                    secondary_matches.append(ss)
            
            for rf in p.get("red_flags", []):
                if rf.lower() in matched_canonical_names or rf.lower() in matched_original_phrases:
                    red_flag_matches.append(rf)
                    
            if not primary_matches and not secondary_matches and not red_flag_matches:
                continue
                
            symptom_score = (len(primary_matches) * 10.0) + (len(secondary_matches) * 4.0) + (len(red_flag_matches) * 15.0)
            
            # Risk factor multipliers (Task 3)
            matched_risk_factors = []
            for rf in p.get("risk_factors", []):
                rf_norm = self._normalize_risk_factor(rf)
                if rf_norm in normalized_history:
                    matched_risk_factors.append(rf)
                    
            n_rf = len(matched_risk_factors)
            if n_rf == 0:
                rf_multiplier = 1.0
            elif n_rf == 1:
                rf_multiplier = 1.15
            elif n_rf == 2:
                rf_multiplier = 1.25
            elif n_rf == 3:
                rf_multiplier = 1.32
            else:
                rf_multiplier = 1.35
                
            score_with_rf = symptom_score * rf_multiplier
            
            # Demographics
            demographic_bonus = 0.0
            demographic_aligned = False
            if patient_age_group in p.get("common_age_groups", []):
                demographic_bonus += 3.0
                demographic_aligned = True
            if sex in p.get("common_sex", []):
                demographic_bonus += 1.0
                
            # --- Chronicity & Mismatch Penalty (Triage Safety) ---
            chronicity_bonus = 0.0
            chronicity_aligned = False
            if patient_duration_pattern == p.get("typical_duration"):
                chronicity_bonus += 2.0
                chronicity_aligned = True
            elif patient_duration_pattern in ["chronic", "progressive"] and p.get("typical_duration") == "acute":
                # Severe penalty for acute diseases when patient complains of chronic symptoms
                chronicity_bonus -= 12.0
            elif patient_duration_pattern == "acute" and p.get("typical_duration") in ["chronic", "progressive"]:
                # Moderate penalty for chronic diseases when patient complains of acute sudden symptoms
                chronicity_bonus -= 5.0
                
            # Authoritative Emergency Boosts (Condition 1 / 3)
            emergency_boost = 0.0
            emergency_triggered = False
            if red_flag_matches and emergency_level in ["critical", "high"]:
                if primary_matches or symptom_score >= 10.0:
                    emergency_boost = 12.0
                    emergency_triggered = True
                    
            raw_clinical_score = score_with_rf + demographic_bonus + chronicity_bonus + emergency_boost
            
            # Map raw clinical score to relative confidence band
            # HIGH: multiple aligned primary symptoms + risk factors + red flags (Condition 9)
            symptom_count = len(primary_matches) + len(secondary_matches)
            if raw_clinical_score >= 24.0 and (len(primary_matches) >= 2 or len(red_flag_matches) >= 1):
                clinical_conf = 70.0 + min((raw_clinical_score - 24.0) * 1.5, 20.0)
                clinical_band = "High Confidence"
            elif raw_clinical_score >= 10.0 or (raw_clinical_score >= 8.0 and len(primary_matches) >= 1):
                clinical_conf = 35.0 + min((raw_clinical_score - 10.0) * 2.0, 34.0)
                clinical_band = "Moderate Confidence"
            else:
                clinical_conf = 5.0 + min(raw_clinical_score * 3.0, 29.0)
                clinical_band = "Low Confidence"
                
            # Single-symptom high confidence hard stop (Condition 9)
            if symptom_count <= 1 and clinical_band == "High Confidence":
                clinical_band = "Moderate Confidence"
                clinical_conf = min(clinical_conf, 65.0)
                
            # Bounded clinical confidence
            clinical_conf = min(clinical_conf, 90.0)
            
            # --- supportive ML probability signal ---
            # Treat ML probability as relative pattern similarity signal (Condition 2)
            ml_prob_raw = ml_probs_dict.get(disease_key, 0.0)
            ml_conf_signal = ml_prob_raw * 100.0
            
            # --- Blended Scoring Strategy (Condition 4) ---
            # 65% clinical / 35% ML weight
            blended_score = (clinical_conf * 0.65) + (ml_conf_signal * 0.35)
            
            # Clinical prioritizations: critical escalated emergency receives priority boost on blended score
            if emergency_triggered:
                blended_score += 8.0
            
            explanation = {
                "clinical_contribution": f"{clinical_conf:.1f}% confidence ({clinical_band}) [Weight 65% = {clinical_conf * 0.65:.1f}%]",
                "ml_contribution": f"{ml_conf_signal:.1f}% relative pattern similarity [Weight 35% = {ml_conf_signal * 0.35:.1f}%]",
                "matched_primary": primary_matches,
                "matched_secondary": secondary_matches,
                "matched_red_flags": red_flag_matches,
                "matched_risk_factors": matched_risk_factors,
                "demographic_alignment": f"Age group '{patient_age_group}' aligned (+3.0)" if demographic_aligned else "No age alignment",
                "chronicity_alignment": f"Chronicity pattern '{patient_duration_pattern}' matched typical duration (+2.0)" if chronicity_aligned else f"Chronicity match adjustment ({chronicity_bonus:.1f})",
                "emergency_boost_applied": emergency_triggered,
                "risk_factor_multiplier": f"{rf_multiplier:.2f}x (bounded)"
            }
            
            hybrid_candidates.append({
                "disease": disease_name,
                "family": p.get("family", "Other"),
                "specialist": specialist,
                "emergency_level": emergency_level,
                "clinical_score": raw_clinical_score,
                "clinical_conf": clinical_conf,
                "clinical_band": clinical_band,
                "ml_score": ml_conf_signal,
                "blended_score": blended_score,
                "symptoms_matched_count": symptom_count,
                "primary_matched_count": len(primary_matches),
                "explanation": explanation,
                "similar_conditions": p.get("similar_conditions", [])
            })
            
        if not hybrid_candidates:
            return self._build_safety_fallback(full_query)
            
        # Sort candidates by blended score descending
        hybrid_candidates.sort(key=lambda x: (x["blended_score"], x["clinical_score"]), reverse=True)
        
        # Sort pure clinical matches for conflict resolution checks
        pure_clinical_candidates = sorted(hybrid_candidates, key=lambda x: x["clinical_score"], reverse=True)
        # Check pure ML top match
        pure_ml_candidates = sorted(hybrid_candidates, key=lambda x: x["ml_score"], reverse=True)
        
        # --- Condition 5: Conflict Resolution ---
        top_hybrid = hybrid_candidates[0]
        top_clinical = pure_clinical_candidates[0]
        top_ml = pure_ml_candidates[0]
        
        conflict_detected = False
        conflict_resolution_reason = None
        
        # Check if the supportive ML prediction strongly disagrees with the authoritative clinical engine
        if top_clinical["disease"] != top_ml["disease"]:
            # Disagreement found. Favor clinical safety (Condition 5)
            if top_hybrid["blended_score"] < 70.0 or top_clinical["emergency_level"] in ["critical", "high"]:
                conflict_detected = True
                conflict_resolution_reason = f"Supportive ML preferred '{top_ml['disease']}' while Authoritative Clinical matched '{top_clinical['disease']}'. Clinical safety override prioritized '{top_clinical['disease']}' with a -10% safety fallback cap."
                
                # Bring the clinical disease back to the top of the hybrid listing
                hybrid_candidates.remove(top_clinical)
                hybrid_candidates.insert(0, top_clinical)
                top_hybrid = top_clinical
                
                # Reduce blended confidence by a conservative safety penalty
                top_hybrid["blended_score"] = max(top_hybrid["blended_score"] - 10.0, 5.0)

        # 5. Differential Diversity Selection (Condition 10)
        # Prevent same-disease family flooding in top-3 differential list
        top_k = []
        seen_families = set()
        
        if hybrid_candidates:
            best = hybrid_candidates[0]
            top_k.append(best)
            seen_families.add(best["family"])
            
            for c in hybrid_candidates[1:]:
                if len(top_k) >= 3:
                    break
                family = c["family"]
                if family not in seen_families:
                    top_k.append(c)
                    seen_families.add(family)
                else:
                    # Allow if candidate score is close (within 85%) or not enough diverse options
                    if c["blended_score"] >= (best["blended_score"] * 0.85):
                        top_k.append(c)
                        
            # Fill remaining top-3 slots
            for c in hybrid_candidates:
                if len(top_k) >= 3:
                    break
                if c not in top_k:
                    top_k.append(c)

        # 6. Final Triage Routing & Emergency Boost Checks (Condition 1)
        top_match = top_k[0]
        
        # Map final blended score back to display confidence band
        final_score = top_match["blended_score"]
        if final_score >= 70.0 and top_match["primary_matched_count"] >= 2:
            final_band = "High Confidence"
        elif final_score >= 35.0:
            final_band = "Moderate Confidence"
        else:
            final_band = "Low Confidence"
            
        # Single-symptom high confidence hard stop (Condition 9)
        if top_match["symptoms_matched_count"] <= 1 and final_band == "High Confidence":
            final_band = "Moderate Confidence"
            final_score = min(final_score, 65.0)
            
        # Capped strictly at 90% absolute ceiling (Condition 2)
        final_conf_value = min(round(final_score, 1), 90.0)
        
        if final_band == "Low Confidence":
            recommended_doctor = "General Physician"
            doctor_reason = ["Diagnostic confidence is Low. Supportive ML and Clinical weights resolved below threshold. Safe triaging to General Physician for standard physical examination."]
            triage_emergency = any(c["emergency_level"] in ["critical", "high"] and c["explanation"]["emergency_boost_applied"] for c in top_k)
        else:
            recommended_doctor = top_match["specialist"]
            doctor_reason = [
                f"Diagnostic candidate is {top_match['disease']} ({final_conf_value}% blended hybrid confidence).",
                f"Supportive ML pattern similarity and clinical features routed safely to {recommended_doctor} care."
            ]
            if conflict_detected and conflict_resolution_reason:
                doctor_reason.append(conflict_resolution_reason)
                
            # Maintain Authoritative Emergency Escalate Flag
            triage_emergency = top_match["emergency_level"] in ["critical", "high"] and top_match["explanation"]["emergency_boost_applied"]

        # Conforms to Medicover's payload matches structure
        formatted_matches = []
        for c in top_k:
            # Re-calibrate individual differential confidence caps
            c_score = c["blended_score"]
            c_band = "Low Confidence"
            if c_score >= 70.0 and c["primary_matched_count"] >= 2:
                c_band = "High Confidence"
            elif c_score >= 35.0:
                c_band = "Moderate Confidence"
                
            if c["symptoms_matched_count"] <= 1 and c_band == "High Confidence":
                c_band = "Moderate Confidence"
                c_score = min(c_score, 65.0)
                
            formatted_matches.append({
                "Possible_Disease": c["disease"],
                "Confidence": f"{min(round(c_score, 1), 90.0)}%",
                "Confidence_Band": c_band,
                "Specialist": c["specialist"],
                "Emergency_Level": c["emergency_level"],
                "Reasons": c["explanation"],
                "Clinical_Mimics": c["similar_conditions"][:3]
            })

        return {
            "query": full_query,
            "extracted_symptoms": list(matched_canonical_names),
            "matches": formatted_matches,
            "recommendedDoctor": recommended_doctor,
            "doctorReason": doctor_reason,
            "triageEmergency": triage_emergency,
            "safetyBackupTriggered": conflict_detected,
            "status": "success"
        }

    def _build_safety_fallback(self, query):
        """
        Builds a safe, non-assertive routing recommendation for vague inputs.
        """
        return {
            "query": query,
            "extracted_symptoms": [],
            "matches": [
                {
                    "Possible_Disease": "General constitutional discomfort",
                    "Confidence": "15.0%",
                    "Confidence_Band": "Low Confidence",
                    "Specialist": "General Physician",
                    "Emergency_Level": "low",
                    "Reasons": {
                        "warning": "Vague or unmapped symptom input. No specific clinical profile matched."
                    },
                    "Clinical_Mimics": []
                }
            ],
            "recommendedDoctor": "General Physician",
            "doctorReason": [
                "Symptom profile does not match any specific disease pathways.",
                "Safe conservative routing to General Physician recommended for direct medical examination."
            ],
            "triageEmergency": False,
            "safetyBackupTriggered": True,
            "status": "fallback"
        }
