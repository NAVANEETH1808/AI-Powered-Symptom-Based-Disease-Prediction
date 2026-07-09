import json
import os
import sys
import math
from collections import defaultdict

# Add current folder to path to import SemanticNormalizer
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
try:
    from semantic_normalizer import SemanticNormalizer
except ImportError:
    # Fallback if imported from elsewhere
    from scratch.semantic_normalizer import SemanticNormalizer

class ProbabilisticReasoningEngine:
    def __init__(self, 
                 profiles_path='data/diseases/disease_profiles.json',
                 taxonomy_path='data/symptoms/symptom_taxonomy.json',
                 index_path='data/symptoms/symptom_lookup_index.json'):
        
        self.profiles_path = profiles_path
        self.taxonomy_path = taxonomy_path
        
        # Load clinical disease profiles
        with open(profiles_path, 'r', encoding='utf-8') as f:
            self.profiles_data = json.load(f)
        self.profiles = self.profiles_data.get('profiles', [])
        
        # Load symptom taxonomy
        with open(taxonomy_path, 'r', encoding='utf-8') as f:
            self.taxonomy_data = json.load(f)
        self.symptoms_list = self.taxonomy_data.get('symptoms', [])
        self.symptoms_by_name = {s['name'].lower(): s for s in self.symptoms_list}
        
        # Initialize SemanticNormalizer
        self.normalizer = SemanticNormalizer(index_path=index_path)
        
        # Strict sex-specific diseases (Condition 7)
        self.strict_female_diseases = {
            "pcos", "ovarian cyst", "ectopic pregnancy", 
            "uterine fibroids", "pelvic inflammatory disease", "endometriosis"
        }
        self.strict_male_diseases = {
            "bph", "benign prostatic hyperplasia", "testicular torsion"
        }
        
        # Risk factor keyword canonical mapping (Condition 3 & 4)
        self.risk_factor_synonyms = {
            "high blood pressure": "hypertension",
            "high bp": "hypertension",
            "pcod": "pcos",
            "diabetes": "diabetes mellitus",
            "diabetic": "diabetes mellitus",
            "smoker": "smoking",
            "smoke": "smoking",
            "tobacco": "smoking",
            "obese": "obesity",
            "overweight": "obesity",
            "arthritis": "arthritis",
            "osteoporosis": "osteoporosis",
            "recent surgery": "recent surgery",
            "immobility": "prolonged immobility"
        }

    def _normalize_risk_factor(self, rf):
        cleaned = rf.lower().strip()
        return self.risk_factor_synonyms.get(cleaned, cleaned)

    def _map_patient_duration(self, duration_str):
        if not duration_str:
            return "unknown"
        dur = duration_str.lower()
        if any(x in dur for x in ["acute", "hour", "day", "sudden", "onset", "1 day", "few hours"]):
            return "acute"
        if any(x in dur for x in ["chronic", "long term", "month", "year", "persistent"]):
            return "chronic"
        if any(x in dur for x in ["episodic", "comes and goes", "attacks", "spells"]):
            return "episodic"
        if any(x in dur for x in ["progressive", "worse", "gradual", "getting worse"]):
            return "progressive"
        if any(x in dur for x in ["recurrent", "frequent", "repeated"]):
            return "recurrent"
        return "unknown"

    def _get_age_group(self, age):
        if age is None:
            return "unknown"
        try:
            age_int = int(age)
            if age_int < 18:
                return "child"
            elif age_int <= 65:
                return "adult"
            else:
                return "elderly"
        except ValueError:
            return "unknown"

    def reason(self, patient_payload):
        """
        Runs weighted probabilistic clinical reasoning over patient payload.
        Returns top-k calibrated suggestions with explainable rationales.
        """
        # 1. Gather patient inputs
        main_symptom = patient_payload.get("symptom", "")
        additional_notes = patient_payload.get("additionalNotes", "")
        medical_history = patient_payload.get("medicalHistory", [])
        age = patient_payload.get("age")
        sex = patient_payload.get("sex", "").lower().strip()
        reported_duration = patient_payload.get("duration", "")
        reported_frequency = patient_payload.get("frequency", "")
        
        # 2. Extract and semantic-normalize symptoms
        full_query = f"{main_symptom}. {additional_notes}".strip(". ")
        extraction_res = self.normalizer.extract_symptoms(full_query)
        extracted_symptoms = extraction_res.get("extracted_symptoms", [])
        
        # Gather set of matched canonical symptom names and original phrases
        matched_canonical_names = set(res["canonical_symptom"].lower() for res in extracted_symptoms)
        matched_original_phrases = set(res["original_phrase"].lower() for res in extracted_symptoms)
        
        # Safeguard/Augment symptom extraction for common clinical keywords in patient query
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
        
        # Normalize patient risk factors
        normalized_history = set(self._normalize_risk_factor(rf) for rf in medical_history)
        
        patient_age_group = self._get_age_group(age)
        patient_duration_pattern = self._map_patient_duration(reported_duration)
        
        disease_candidates = []
        
        # 3. Score all disease profiles
        for p in self.profiles:
            disease_name = p["disease"]
            disease_key = disease_name.lower()
            specialist = p.get("recommended_specialist", "General Physician")
            emergency_level = p.get("emergency_level", "low")
            
            # --- Condition 7: Sex Specific Hard-Stops ---
            if sex == "male" and disease_key in self.strict_female_diseases:
                continue
            if sex == "female" and disease_key in self.strict_male_diseases:
                continue
            
            # Match counts and weights
            primary_matches = []
            secondary_matches = []
            red_flag_matches = []
            
            # Count matches based on BOTH canonical and original matched phrases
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
            
            # Calculate base score (Condition 2 & 9)
            # Primary = 10pts, Secondary = 4pts, Red Flag = 15pts (Condition 2 Task 2)
            symptom_score = (len(primary_matches) * 10.0) + (len(secondary_matches) * 4.0) + (len(red_flag_matches) * 15.0)
            
            # If absolutely no symptoms of this disease match, score is 0
            if not primary_matches and not secondary_matches and not red_flag_matches:
                continue
                
            # --- Condition 4: Bounded Risk Factor Amplification ---
            # Match patient's history to disease risk factors
            matched_risk_factors = []
            for rf in p.get("risk_factors", []):
                rf_norm = self._normalize_risk_factor(rf)
                if rf_norm in normalized_history:
                    matched_risk_factors.append(rf)
            
            # Bounded amplification (diminishing returns & capped ceiling)
            # 1 match = +15%, 2 matches = +25%, 3 matches = +32%, 4+ matches = +35% max cap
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
            
            # --- Demographic Alignment ---
            demographic_bonus = 0.0
            demographic_aligned = False
            if patient_age_group in p.get("common_age_groups", []):
                demographic_bonus += 3.0
                demographic_aligned = True
            if sex in p.get("common_sex", []):
                demographic_bonus += 1.0
                
            # --- Chronicity Alignment ---
            chronicity_bonus = 0.0
            chronicity_aligned = False
            if patient_duration_pattern == p.get("typical_duration"):
                chronicity_bonus += 2.0
                chronicity_aligned = True
                
            # --- Condition 3: Bounded Emergency Escalation ---
            # Boost matches for critical diseases but ONLY if red flags AND some contextual alignment is present
            emergency_boost = 0.0
            emergency_triggered = False
            if red_flag_matches and emergency_level in ["critical", "high"]:
                # Require either at least one matched primary symptom OR a baseline score >= 10 to boost
                if primary_matches or symptom_score >= 10.0:
                    emergency_boost = 12.0  # Safe escalation that doesn't completely override unrelated evidence
                    emergency_triggered = True
            
            raw_score = score_with_rf + demographic_bonus + chronicity_bonus + emergency_boost
            
            # Ensure explainability blocks are populated (Condition 8)
            explanation = {
                "matched_primary": primary_matches,
                "matched_secondary": secondary_matches,
                "matched_red_flags": red_flag_matches,
                "matched_risk_factors": matched_risk_factors,
                "demographic_alignment": f"Age group '{patient_age_group}' aligned (+3.0)" if demographic_aligned else "No age alignment",
                "chronicity_alignment": f"Chronicity pattern '{patient_duration_pattern}' matched typical duration (+2.0)" if chronicity_aligned else "No chronicity alignment",
                "emergency_boost_applied": emergency_triggered,
                "risk_factor_multiplier": f"{rf_multiplier:.2f}x (bounded)"
            }
            
            disease_candidates.append({
                "disease": disease_name,
                "family": p.get("family", "Other"),
                "specialist": specialist,
                "emergency_level": emergency_level,
                "raw_score": raw_score,
                "symptoms_matched_count": len(primary_matches) + len(secondary_matches),
                "primary_matched_count": len(primary_matches),
                "explanation": explanation,
                "similar_conditions": p.get("similar_conditions", [])
            })
            
        # If absolutely no candidates, or only vague tingling toe type symptoms
        # trigger safety fallback (Condition 6)
        is_vague_input = False
        if len(extracted_symptoms) <= 1:
            # Check if the query is a very simple vague sentence
            if len(full_query.split()) < 15 and not medical_history:
                # Tingling toe or slight discomfort checks
                if "toe" in cleaned_query or "finger" in cleaned_query or "weird feeling" in cleaned_query:
                    is_vague_input = True

        if not disease_candidates or is_vague_input:
            return self._build_safety_fallback(full_query)
            
        # Sort candidates by raw score descending
        disease_candidates.sort(key=lambda x: x["raw_score"], reverse=True)
        
        # 4. Calibrate Relative Confidence Bands (Condition 1, 2 & 9)
        max_score = disease_candidates[0]["raw_score"]
        
        # Normalization into relative confidence values
        # Displayed confidence values represent evidence strength, capped strictly at 90% (Condition 2)
        calibrated_candidates = []
        for c in disease_candidates:
            raw = c["raw_score"]
            primary_count = c["primary_matched_count"]
            symptom_count = c["symptoms_matched_count"]
            
            # Mathematical probability calculation
            # Use relative scale based on top match, but calibrate absolute bands
            if max_score > 0:
                relative_ratio = raw / max_score
            else:
                relative_ratio = 0.0
                
            # Base absolute confidence assignment
            if raw >= 24.0 and primary_count >= 2:
                # HIGH Confidence - Aligned primary symptoms + risk factors/demographics (Condition 9)
                base_conf = 70.0 + (relative_ratio * 20.0)
                band = "High Confidence"
            elif raw >= 10.0 or (raw >= 8.0 and primary_count >= 1):
                # MODERATE Confidence - Reasonable support
                base_conf = 35.0 + (relative_ratio * 30.0)
                band = "Moderate Confidence"
            else:
                # LOW Confidence - Weak evidence / partial match
                base_conf = 5.0 + (relative_ratio * 25.0)
                band = "Low Confidence"
            
            # Condition 9: Avoid single-symptom high confidence
            if symptom_count <= 1 and band == "High Confidence":
                band = "Moderate Confidence"
                base_conf = min(base_conf, 65.0)
                
            # Condition 2: Hard Cap at 90% absolute ceiling
            calibrated_conf = min(round(base_conf, 1), 90.0)
            
            c["confidence_value"] = calibrated_conf
            c["confidence_band"] = band
            calibrated_candidates.append(c)
            
        # --- Condition 5: Differential Diagnosis Diversity ---
        # Select top-k while ensuring we represent clinically diverse families if scores are close
        top_k = []
        seen_families = set()
        
        # We greedily accept the absolute best match
        if calibrated_candidates:
            best = calibrated_candidates[0]
            top_k.append(best)
            seen_families.add(best["family"])
            
            # For the remaining candidates, we want to maintain diverse family representations
            # if they have a decent score (e.g. at least 35% of the top match) to encourage clinical mimics.
            for c in calibrated_candidates[1:]:
                if len(top_k) >= 3:
                    break
                family = c["family"]
                # If family is already in top_k, we only allow it if it's a high score,
                # otherwise we prefer a different family candidate if available to diversify the differential.
                if family not in seen_families:
                    top_k.append(c)
                    seen_families.add(family)
                else:
                    # Still allow if we don't have enough candidates, or score is very close
                    if c["raw_score"] >= (best["raw_score"] * 0.8):
                        top_k.append(c)
            
            # Fill up to 3 with remaining candidates if not yet full
            for c in calibrated_candidates:
                if len(top_k) >= 3:
                    break
                if c not in top_k:
                    top_k.append(c)
        
        # If top match is Low Confidence, routing falls back safely (Condition 6)
        is_low_confidence = top_k[0]["confidence_band"] == "Low Confidence" if top_k else True
        
        if is_low_confidence:
            recommended_doctor = "General Physician"
            doctor_reason = ["Primary diagnostic indicators are weak; safe triaging to General Physician for comprehensive in-person clinical assessment."]
            triage_emergency = any(c["emergency_level"] in ["critical", "high"] and c["explanation"]["emergency_boost_applied"] for c in top_k)
        else:
            # Determine specialist routing based on top candidate
            top_match = top_k[0]
            recommended_doctor = top_match["specialist"]
            doctor_reason = [
                f"Top diagnostic suggestion is {top_match['disease']} ({top_match['confidence_value']}% relative confidence).",
                f"Clinically aligned with {recommended_doctor} care profile based on symptom and risk factor mapping."
            ]
            triage_emergency = top_match["emergency_level"] in ["critical", "high"] and top_match["explanation"]["emergency_boost_applied"]

        # Build clean display matches conforming to Medicover's payload structure
        formatted_matches = []
        for c in top_k:
            formatted_matches.append({
                "Possible_Disease": c["disease"],
                "Confidence": f"{c['confidence_value']}%",
                "Confidence_Band": c["confidence_band"],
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
            "safetyBackupTriggered": False,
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
