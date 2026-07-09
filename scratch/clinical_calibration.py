import json
import os
import sys
import pandas as pd
import numpy as np
import joblib

# Add current folder to path to import HybridMLReasoningEngine
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
try:
    from hybrid_ml_reasoning import HybridMLReasoningEngine
except ImportError:
    from scratch.hybrid_ml_reasoning import HybridMLReasoningEngine

class ClinicalCalibrationEngine(HybridMLReasoningEngine):
    def __init__(self, 
                 profiles_path='data/diseases/disease_profiles.json',
                 taxonomy_path='data/symptoms/symptom_taxonomy.json',
                 index_path='data/symptoms/symptom_lookup_index.json',
                 epidemiology_path='data/diseases/epidemiology_profiles.json',
                 model_path='ml_random_forest.pkl'):
        
        # Initialize the Hybrid ML reasoning engine superclass
        super().__init__(profiles_path, taxonomy_path, index_path, model_path)
        
        self.epidemiology_path = epidemiology_path
        
        # Load epidemiology profiles and cache them (Condition 11: fast load)
        with open(epidemiology_path, 'r', encoding='utf-8') as f:
            self.epi_data = json.load(f)
        self.epidemiology = {e["disease"].lower(): e for e in self.epi_data["profiles"]}
        
        # Low specificity clinical symptoms (Condition 9)
        self.low_specificity_symptoms = {
            "fatigue", "dizziness", "generalized weakness", "weakness",
            "body aches", "pain", "nausea", "headache", "heartburn"
        }
        
        # High specificity red flags (Condition 5)
        self.high_specificity_red_flags = {
            "facial drooping", "coughing blood", "black stool", "seizures",
            "fainting", "sudden weakness", "chest pressure", "loss of vision",
            "blood in stool", "blood in urine", "inability to urinate"
        }

    def reason(self, patient_payload):
        """
        Runs advanced hybrid diagnostic reasoning augmented with clinical prevalence,
        temporal progression constraints, false-positive suppression, and triage safety overrides.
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
        
        # Clinical keyword extraction safeguards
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
        
        # Check low-confidence vague inputs (Condition 6 & 8)
        is_vague_input = False
        if len(extracted_symptoms) <= 1:
            if len(full_query.split()) < 15 and not medical_history:
                if "toe" in cleaned_query or "finger" in cleaned_query or "weird feeling" in cleaned_query:
                    is_vague_input = True
                    
        # If the only matched symptoms are vague low-specificity terms, prevent false escalation
        # and trigger GP safety fallback directly (Condition 6 & 8)
        matched_symptoms_set = matched_canonical_names.union(matched_original_phrases)
        if matched_symptoms_set.issubset(self.low_specificity_symptoms) and not medical_history:
            if len(matched_symptoms_set) <= 1:
                is_vague_input = True
                
        if is_vague_input or not matched_canonical_names:
            return self._build_safety_fallback(full_query)
            
        # 3. Generate supportive ML predictions (cached model)
        try:
            df_features = self._build_ml_features(patient_payload, extracted_symptoms)
            ml_proba = self.pipe.predict_proba(df_features)[0]
            ml_classes = self.pipe.classes_
            ml_probs_dict = {c.lower(): prob for c, prob in zip(ml_classes, ml_proba)}
        except Exception as e:
            ml_probs_dict = {}
            print(f"  Note: Supportive ML prediction failed, using clinical fallback: {e}")

        # 4. Score all clinical profiles and blend
        hybrid_candidates = []
        for p in self.profiles:
            disease_name = p["disease"]
            disease_key = disease_name.lower()
            specialist = p.get("recommended_specialist", "General Physician")
            emergency_level = p.get("emergency_level", "low")
            
            # --- strict sex hard-stops override ML (No soft exceptions) ---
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
            
            # --- Condition 5: High-Specificity Red Flags ---
            # Identify triage-critical red flags that override rarity penalties
            has_high_specificity_rf = any(rf.lower() in self.high_specificity_red_flags for rf in red_flag_matches)
            
            # Risk factor multipliers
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
                
            # --- Condition 3: Temporal Reasoning with Atypical Presentation exceptions ---
            # Penalize temporal mismatch to reduce confidence, but do NOT completely eliminate
            chronicity_bonus = 0.0
            chronicity_aligned = False
            if patient_duration_pattern == p.get("typical_duration"):
                chronicity_bonus += 2.0
                chronicity_aligned = True
            elif patient_duration_pattern in ["chronic", "progressive"] and p.get("typical_duration") == "acute":
                # Mismatch penalty: modest if triage red flags are present, severe if not (Condition 3)
                if has_high_specificity_rf:
                    chronicity_bonus -= 5.0  # subacute/atypical presentation allowance
                else:
                    chronicity_bonus -= 12.0
            elif patient_duration_pattern == "acute" and p.get("typical_duration") in ["chronic", "progressive"]:
                if has_high_specificity_rf:
                    chronicity_bonus -= 2.0
                else:
                    chronicity_bonus -= 5.0
                    
            # --- Condition 9: Low-Specificity Terms must never escalate emergencies alone ---
            emergency_boost = 0.0
            emergency_triggered = False
            if red_flag_matches and emergency_level in ["critical", "high"]:
                # Disable emergency boost entirely if matched symptoms are exclusively low specificity
                all_matched_syms = set(primary_matches + red_flag_matches)
                if not all_matched_syms.issubset(self.low_specificity_symptoms):
                    if primary_matches or symptom_score >= 10.0:
                        emergency_boost = 12.0
                        emergency_triggered = True
                        
            raw_clinical_score = score_with_rf + demographic_bonus + chronicity_bonus + emergency_boost
            
            # --- Condition 2: False-Positive Penalties (Targeting low-specificity vague matches) ---
            # Suppress high false-positive risk profiles on weak/vague evidence
            epi = self.epidemiology.get(disease_key, {})
            fp_risk = epi.get("false_positive_risk", "low")
            
            fp_penalty_applied = False
            if fp_risk == "high" and not has_high_specificity_rf:
                all_matched_syms = set(primary_matches + secondary_matches)
                if len(primary_matches) == 0 or len(all_matched_syms) <= 1:
                    if all_matched_syms.issubset(self.low_specificity_symptoms):
                        raw_clinical_score -= 15.0  # False-positive suppression penalty
                        fp_penalty_applied = True

            # --- Condition 1 & 4: Prevalence-Aware Weighting ---
            # Prevents unrealistic rare disease dominance under weak evidence (Condition 4)
            prevalence = epi.get("prevalence", "moderate")
            commonality_weight = epi.get("commonality_weight", 0.50)
            
            prevalence_boost = 0.0
            if prevalence == "common":
                prevalence_boost += 4.0
            elif prevalence == "moderate":
                prevalence_boost += 1.0
            else:
                # Rare disease. Apply penalty ONLY if high-specificity red flags are absent (Condition 1 & 5)
                if not has_high_specificity_rf and not emergency_triggered:
                    prevalence_boost -= 3.0  # prevalence suppression
                    
            raw_clinical_score += prevalence_boost

            # Map raw clinical score to relative confidence band
            # Capped strictly at 90% (Condition 6)
            symptom_count = len(primary_matches) + len(secondary_matches)
            
            # Rare diseases require stronger clinical evidence before High Confidence
            required_raw_threshold = 28.0 if prevalence == "rare" else 24.0
            
            if raw_clinical_score >= required_raw_threshold and (len(primary_matches) >= 2 or has_high_specificity_rf):
                clinical_conf = 70.0 + min((raw_clinical_score - required_raw_threshold) * 1.5, 20.0)
                clinical_band = "High Confidence"
            elif raw_clinical_score >= 10.0 or (raw_clinical_score >= 8.0 and len(primary_matches) >= 1):
                clinical_conf = 35.0 + min((raw_clinical_score - 10.0) * 2.0, 34.0)
                clinical_band = "Moderate Confidence"
            else:
                clinical_conf = 5.0 + min(raw_clinical_score * 3.0, 29.0)
                clinical_band = "Low Confidence"
                
            # Single-symptom high confidence hard stop (Condition 6)
            if symptom_count <= 1 and clinical_band == "High Confidence":
                clinical_band = "Moderate Confidence"
                clinical_conf = min(clinical_conf, 65.0)
                
            # Bounded clinical confidence
            clinical_conf = min(clinical_conf, 90.0)
            
            # --- supportive ML probability signal ---
            # Treat ML probability as relative pattern similarity signal (Condition 2)
            ml_prob_raw = ml_probs_dict.get(disease_key, 0.0)
            ml_conf_signal = ml_prob_raw * 100.0
            
            # --- Blended Scoring Strategy ---
            # 65% clinical / 35% ML weight
            blended_score = (clinical_conf * 0.65) + (ml_conf_signal * 0.35)
            
            # Clinical emergency prioritizations
            if emergency_triggered:
                blended_score += 8.0
            
            explanation = {
                "clinical_contribution": f"{clinical_conf:.1f}% confidence ({clinical_band}) [Weight 65% = {clinical_conf * 0.65:.1f}%]",
                "ml_contribution": f"{ml_conf_signal:.1f}% relative pattern similarity [Weight 35% = {ml_conf_signal * 0.35:.1f}%]",
                "epidemiology_factors": f"Prevalence: {prevalence.upper()} (commonality weight: {commonality_weight:.2f}) [Prevalence boost: {prevalence_boost:+.1f}]",
                "matched_primary": primary_matches,
                "matched_secondary": secondary_matches,
                "matched_red_flags": red_flag_matches,
                "matched_risk_factors": matched_risk_factors,
                "demographic_alignment": f"Age group '{patient_age_group}' aligned (+3.0)" if demographic_aligned else "No age alignment",
                "chronicity_alignment": f"Chronicity pattern '{patient_duration_pattern}' matched typical duration (+2.0)" if chronicity_aligned else f"Chronicity mismatch penalty applied ({chronicity_bonus:.1f})",
                "emergency_boost_applied": emergency_triggered,
                "false_positive_suppressed": fp_penalty_applied,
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

        # 5. Differential Diversity Selection (Condition 7)
        # Prevent same-disease family flooding in top-3 differential list (Condition 7)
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

        # 6. Final Triage Routing & Emergency Boost Checks (Condition 12)
        top_match = top_k[0]
        
        # Map final blended score back to display confidence band (Condition 6)
        final_score = top_match["blended_score"]
        if final_score >= 70.0 and top_match["primary_matched_count"] >= 2:
            final_band = "High Confidence"
        elif final_score >= 35.0:
            final_band = "Moderate Confidence"
        else:
            final_band = "Low Confidence"
            
        # Single-symptom high confidence hard stop (Condition 6)
        if top_match["symptoms_matched_count"] <= 1 and final_band == "High Confidence":
            final_band = "Moderate Confidence"
            final_score = min(final_score, 65.0)
            
        # Capped strictly at 90% absolute ceiling (Condition 6)
        final_conf_value = min(round(final_score, 1), 90.0)
        
        if final_band == "Low Confidence":
            recommended_doctor = "General Physician"
            doctor_reason = ["Diagnostic confidence is Low. Supportive ML, Clinical, and Epidemiology weights resolved below threshold. Safe triaging to General Physician for standard physical examination."]
            triage_emergency = any(c["emergency_level"] in ["critical", "high"] and c["explanation"]["emergency_boost_applied"] for c in top_k)
        else:
            recommended_doctor = top_match["specialist"]
            doctor_reason = [
                f"Diagnostic candidate is {top_match['disease']} ({final_conf_value}% blended hybrid confidence).",
                f"Supportive ML pattern similarity, epidemiology weights, and clinical features routed safely to {recommended_doctor} care."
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
                "Clinical_Mimics": c["similar_conditions"][:3],
                "Family": c["family"]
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
