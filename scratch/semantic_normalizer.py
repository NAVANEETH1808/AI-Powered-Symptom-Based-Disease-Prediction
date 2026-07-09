import json
import re
import difflib

class SemanticNormalizer:
    def __init__(self, index_path='data/symptoms/symptom_lookup_index.json'):
        with open(index_path, 'r', encoding='utf-8') as f:
            self.index = json.load(f)
        
        self.canonical = self.index['canonical']
        self.reverse_synonyms = self.index['reverse_synonyms']
        self.emergencies = self.index['emergencies']
        
        # Ambiguous terms that must not be aggressively normalized
        self.ambiguous_keywords = {
            "weakness": {
                "description": "Can be neurological (stroke-like) or constitutional (general fatigue/myalgia).",
                "options": ["sudden weakness", "generalized weakness", "muscle weakness"]
            },
            "pressure": {
                "description": "Can be cardiac (chest pressure) or ENT-related (sinus pressure).",
                "options": ["chest pressure", "sinus pressure"]
            },
            "burning": {
                "description": "Can be gastrointestinal (heartburn) or urological (painful urination).",
                "options": ["heartburn", "painful urination"]
            },
            "fatigue": {
                "description": "Highly general constitutional symptom matching multiple syndromes.",
                "options": ["fatigue"]
            },
            "dizziness": {
                "description": "Can be neurological (vertigo) or cardiovascular/postural.",
                "options": ["dizziness", "lightheadedness on standing"]
            },
            "numbness": {
                "description": "Neurological symptom requiring specific localization.",
                "options": ["numbness"]
            }
        }
        
        # Metaphorical and non-clinical expressions to prevent false positives
        self.metaphorical_filters = {
            "burning": ["burning desire", "burning candle", "burning bridges", "burning down"],
            "pressure": ["pressure at work", "work pressure", "peer pressure", "social pressure", "under pressure"]
        }
        
        # Sort synonym keys by word count (descending), then character length (descending)
        # to guarantee longest-match priority!
        self.sorted_patterns = sorted(
            self.reverse_synonyms.keys(),
            key=lambda x: (len(x.split()), len(x)),
            reverse=True
        )

    def clean_text(self, text):
        if not text:
            return ""
        text = text.lower().strip()
        # Clean basic punctuation but keep apostrophes (e.g. can't) and hyphens
        text = re.sub(r'[^\w\s\'-]', ' ', text)
        # Collapse multiple spaces
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def calculate_edit_distance_similarity(self, word1, word2):
        # Strict conservative check for typos
        if len(word1) < 4 or len(word2) < 4:
            return 0.0
            
        # Prevent dangerous typo normalization (like pain -> panic, cold -> colon)
        forbidden_pairs = {("pain", "panic"), ("panic", "pain"), ("cold", "colon"), ("colon", "cold")}
        if (word1, word2) in forbidden_pairs:
            return 0.0
            
        return difflib.SequenceMatcher(None, word1, word2).ratio()

    def extract_symptoms(self, query):
        original_query = query
        cleaned_query = self.clean_text(query)
        
        matched_results = []
        unmatched_parts = []
        
        # Work on a mutable copy of the cleaned query text
        temp_query = cleaned_query
        
        # 1. Longest-match priority search
        for pattern in self.sorted_patterns:
            # Enforce strict word boundary checks
            escaped_pattern = re.escape(pattern)
            regex_pattern = rf'\b{escaped_pattern}\b'
            
            matches = list(re.finditer(regex_pattern, temp_query))
            if matches:
                canonical_name = self.reverse_synonyms[pattern]
                
                # Check for ambiguous term criteria
                is_ambiguous = False
                matched_keyword = None
                
                # Match against base ambiguous terms
                for kw in self.ambiguous_keywords.keys():
                    if pattern == kw:
                        is_ambiguous = True
                        matched_keyword = kw
                        break
                
                for m in matches:
                    start, end = m.start(), m.end()
                    original_phrase = temp_query[start:end]
                    
                    match_entry = {
                        "original_phrase": original_phrase,
                        "canonical_symptom": canonical_name,
                        "is_emergency": canonical_name in self.emergencies,
                        "is_ambiguous": is_ambiguous,
                        "confidence": "high" if not is_ambiguous else "low"
                    }
                    
                    if is_ambiguous:
                        match_entry["potential_mappings"] = self.ambiguous_keywords[matched_keyword]["options"]
                        match_entry["warning"] = f"Ambiguous term '{original_phrase}' was detected. Aggressive mapping avoided."
                    
                    matched_results.append(match_entry)
                    
                    # Replace matched substring with spaces to prevent shorter subparts from matching
                    # while preserving indices and other word boundaries!
                    temp_query = temp_query[:start] + (" " * (end - start)) + temp_query[end:]
        
        # 1.5 Standalone Ambiguous Keywords Scan (Condition 2)
        # Scan remaining temp_query for standalone vague keywords that were not matched as part of longer phrases
        for kw, kw_meta in self.ambiguous_keywords.items():
            # Check metaphorical and non-clinical filters to prevent false positives
            is_metaphorical = False
            if kw in self.metaphorical_filters:
                for filter_phrase in self.metaphorical_filters[kw]:
                    if filter_phrase in cleaned_query:
                        is_metaphorical = True
                        break
            if is_metaphorical:
                continue
                
            regex_kw = rf'\b{re.escape(kw)}\b'
            matches_kw = list(re.finditer(regex_kw, temp_query))
            if matches_kw:
                for m in matches_kw:
                    start, end = m.start(), m.end()
                    original_phrase = temp_query[start:end]
                    
                    matched_results.append({
                        "original_phrase": original_phrase,
                        "canonical_symptom": kw,
                        "is_emergency": False,
                        "is_ambiguous": True,
                        "confidence": "low",
                        "potential_mappings": kw_meta["options"],
                        "warning": f"Ambiguous term '{original_phrase}' was detected. Aggressive mapping avoided."
                    })
                    
                    temp_query = temp_query[:start] + (" " * (end - start)) + temp_query[end:]
        
        # 2. Conservative Typo Correction for remaining unmatched tokens
        remaining_words = [w for w in temp_query.split() if w.strip()]
        for word in remaining_words:
            if len(word) < 4:
                continue
                
            best_match = None
            best_sim = 0.0
            
            for pattern in self.reverse_synonyms.keys():
                if ' ' in pattern or len(pattern) < 4:
                    continue
                sim = self.calculate_edit_distance_similarity(word, pattern)
                if sim > 0.85 and sim > best_sim:
                    best_sim = sim
                    best_match = pattern
            
            if best_match and best_sim >= 0.88:
                canonical_name = self.reverse_synonyms[best_match]
                matched_results.append({
                    "original_phrase": word,
                    "canonical_symptom": canonical_name,
                    "is_emergency": canonical_name in self.emergencies,
                    "is_ambiguous": canonical_name in self.ambiguous_keywords,
                    "confidence": "moderate",
                    "notes": f"Typo corrected from '{word}' to '{best_match}' (similarity: {best_sim:.2f})"
                })
            else:
                unmatched_parts.append(word)
                
        # 3. Emergency Term Safety Override (never fail silently on high-risk phrases)
        emergency_trigger_words = [
            "chest pressure", "facial drooping", "black stool", "coughing blood", 
            "slurred speech", "seizures", "fainting", "neck stiffness", 
            "confusion", "sudden weakness"
        ]
        
        for eq in emergency_trigger_words:
            if eq in cleaned_query:
                already_matched = any(
                    res["original_phrase"] == eq or eq in res["original_phrase"] 
                    for res in matched_results
                )
                if not already_matched:
                    canonical_name = self.reverse_synonyms.get(eq, eq)
                    matched_results.append({
                        "original_phrase": eq,
                        "canonical_symptom": canonical_name,
                        "is_emergency": True,
                        "is_ambiguous": False,
                        "confidence": "high",
                        "notes": "Emergency safety override triggered to prevent match truncation."
                    })
        
        # 4. Deduplicate matched results
        unique_results = []
        seen = set()
        for res in matched_results:
            key = (res["canonical_symptom"], res["original_phrase"])
            if key not in seen:
                seen.add(key)
                unique_results.append(res)
                
        return {
            "query": original_query,
            "cleaned_query": cleaned_query,
            "extracted_symptoms": unique_results,
            "has_emergency": any(res["is_emergency"] for res in unique_results),
            "unmatched_tokens": unmatched_parts
        }

    def detect_conflicts(self):
        # Runs analysis for synonym mapping overlaps and returns a report dictionary
        overlaps = {}
        # Direct search for synonym conflicts
        synonyms_map = {}
        for syn, canonical in self.reverse_synonyms.items():
            if syn in synonyms_map:
                if synonyms_map[syn] != canonical:
                    if syn not in overlaps:
                        overlaps[syn] = [synonyms_map[syn]]
                    overlaps[syn].append(canonical)
            else:
                synonyms_map[syn] = canonical
                
        return {
            "direct_overlaps": overlaps,
            "ambiguous_keywords": list(self.ambiguous_keywords.keys())
        }
