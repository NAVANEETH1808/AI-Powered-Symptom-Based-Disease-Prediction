from flask import Flask, request, jsonify, g, render_template
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

from prometheus_client import Counter, Histogram, generate_latest
from prometheus_client import CONTENT_TYPE_LATEST

app = Flask(__name__)
# Metrics definitions (low cardinality)
REQUEST_COUNT = Counter('medicover_request_total', 'Total number of requests', ['endpoint', 'method', 'status_code', 'mode'])
REQUEST_LATENCY = Histogram('medicover_request_latency_seconds', 'Request latency in seconds', ['endpoint', 'method', 'mode'])
EMERGENCY_ESCALATIONS = Counter('medicover_emergency_escalations_total', 'Count of emergency escalations', ['endpoint'])
FALLBACK_ACTIVATIONS = Counter('medicover_fallback_activations_total', 'Count of fallback model activations', ['endpoint'])
ML_DISAGREEMENT = Counter('medicover_ml_disagreement_total', 'Count of ML disagreement overrides', ['endpoint'])
ERROR_COUNT = Counter('medicover_error_total', 'Count of error responses', ['endpoint', 'status_code'])

from flask_cors import CORS
import pandas as pd
import requests
import sys
import os
import uuid
import time
import re
import json
from datetime import datetime
from functools import wraps
from threading import Lock

# Centralized System Imports (Condition 10 & 12)
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "scratch"))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "config"))

try:
    import settings
except ImportError:
    from config import settings

try:
    import platform_logging
except ImportError:
    from scratch import platform_logging

# Patient record logger (Phase 1 — isolated, graceful on import failure)
try:
    import patient_logger
except ImportError:
    patient_logger = None

# AI specialist fallback (Phase 2 — isolated, graceful on import failure)
try:
    import ai_fallback
except ImportError:
    ai_fallback = None

# Max content length limit of 1MB (Condition 7)
app.config['MAX_CONTENT_LENGTH'] = settings.MAX_CONTENT_LENGTH

# Add CORS support
CORS(app)

# Load CSV gracefully
try:
    df = pd.read_csv("disease_symptoms.csv")
except Exception as e:
    print(f"Error loading CSV: {e}")
    df = pd.DataFrame()

# Initialize SemanticNormalizer safely at startup
try:
    from semantic_normalizer import SemanticNormalizer
    semantic_normalizer = SemanticNormalizer()
    print("[OK] SemanticNormalizer initialized successfully in Flask application.")
except Exception as e:
    print(f"[ERROR] Failed to load SemanticNormalizer at startup (fails safe): {e}")
    semantic_normalizer = None

# Static Upstream Config
OLLAMA_URL = "http://localhost:11434/api/generate"

# Mappings for context matching (backward compatibility preserved - Condition 13)
SEVERITY_MAP = {
    "mild": "mild",
    "moderate": "moderate",
    "severe": "severe",
    "very severe": "severe"
}

FREQUENCY_MAP = {
    "constant": "constant",
    "frequently": "frequent",
    "sometimes": "occasional",
    "rarely": "occasional",
    "only during activity": "occasional",
    "comes and goes": "occasional"
}

DURATION_MAP = {
    "few hours": "<1 day",
    "1 day": "<3 days",
    "2–3 days": "<3 days",
    "1 week": "<5 days",
    "few weeks": "<5 days",
    "more than 1 month": "chronic",
    "long term / chronic": "chronic"
}

SYMPTOM_MAPPING = {
    "chest pain": ["chest pain", "angina", "chest tightness", "chest pressure", "breathlessness", "shortness of breath", "sweating", "dyspnea", "heart palpitations", "cardiac"],
    "headache": ["headache", "migraine", "head pain", "throbbing head", "confusion", "stiff neck"],
    "runny nose": ["runny nose", "congestion", "sneezing", "nasal discharge", "cold", "flu", "cough"],
    "back pain": ["back pain", "backache", "spine pain", "lumber pain", "sciatica", "lower back"],
    "knee pain": ["knee pain", "joint pain", "knee soreness", "patella", "arthritis", "stiffness"],
    "rash": ["rash", "dermatitis", "eczema", "skin outbreak", "hives", "red spots", "lesion", "urticaria", "scabies"],
    "abdominal pain": ["abdominal pain", "stomach pain", "stomach ache", "belly pain", "cramps", "pelvic pain", "pelvic", "bloating", "ovarian", "pcos", "pcod", "menstrual", "nausea", "vomiting", "diarrhea"],
    "blurred vision": ["blurred vision", "double vision", "blurry eyes", "eye strain", "vision loss", "vision"],
    "itching": ["itching", "itchy skin", "pruritus", "scratching"]
}

# --- Thread-Safe IP-Based Rate Limiting Middleware (Condition 4) ---
rate_limit_cache = {}
cache_lock = Lock()

def rate_limit_protect(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            client_ip = request.remote_addr or "127.0.0.1"
            current_time = time.time()
            window = settings.RATE_LIMIT_WINDOW
            limit = settings.RATE_LIMIT_LIMIT
            
            with cache_lock:
                if client_ip not in rate_limit_cache:
                    rate_limit_cache[client_ip] = []
                
                # Filter old timestamps outside the current sliding window
                rate_limit_cache[client_ip] = [t for t in rate_limit_cache[client_ip] if current_time - t < window]
                
                if len(rate_limit_cache[client_ip]) >= limit:
                    audit_id = getattr(g, "audit_id", "aud-unknown")
                    trace_id = getattr(g, "trace_id", "trc-unknown")
                    platform_logging.logger.warning(
                        f"Rate limit hit for client IP hash: {platform_logging.hash_client_ip(client_ip)}",
                        extra={"audit_id": audit_id, "trace_id": trace_id}
                    )
                    return jsonify({
                        "error": "Too Many Requests",
                        "message": "API rate limit exceeded. Please try again in a few moments.",
                        "audit_id": audit_id
                    }), 429
                
                rate_limit_cache[client_ip].append(current_time)
        except Exception as rl_err:
            # Under Condition 4, rate limiting failures must decline safely
            audit_id = getattr(g, "audit_id", "aud-unknown")
            trace_id = getattr(g, "trace_id", "trc-unknown")
            platform_logging.logger.error(
                f"Rate limiter exception caught, bypassed safely: {rl_err}",
                extra={"audit_id": audit_id, "trace_id": trace_id}
            )
            
        return f(*args, **kwargs)
    return decorated_function

# --- Clinical-Semantic Input Sanitization (Condition 5) ---
def sanitize_clinical_input(text):
    """
    Strips scripts and tag injection elements while fully preserving alphanumeric clinical phrases
    such as 'chest pressure', 'facial drooping', or 'black stool' intact.
    """
    if not text or not isinstance(text, str):
        return text or ""
    
    # Cap string length to block stack exhaustion attacks
    text = text[:1000]
    
    # Strip script contents and basic HTML tags
    clean = re.sub(r'<script.*?>.*?</script>', '', text, flags=re.DOTALL | re.IGNORECASE)
    clean = re.sub(r'<.*?>', '', clean)
    
    # Strip database/script command sequences
    clean = clean.replace("$", "").replace("{", "").replace("}", "")
    
    return clean.strip()

# --- Lazy Calibration Engine Loader (Condition 2 & 9) ---
calibration_engine_instance = None
calibration_engine_initialized = False

def get_calibration_engine():
    global calibration_engine_instance, calibration_engine_initialized
    if calibration_engine_initialized:
        return calibration_engine_instance
        
    try:
        from clinical_calibration import ClinicalCalibrationEngine
        calibration_engine_instance = ClinicalCalibrationEngine()
        calibration_engine_initialized = True
        print("[OK] ClinicalCalibrationEngine lazily loaded and cached successfully.")
    except Exception as e:
        print(f"[ERROR] Failed to load ClinicalCalibrationEngine dynamically: {e}")
        calibration_engine_instance = None
        # Set initialized to True to prevent repeated slow failing import loops (Condition 9)
        calibration_engine_initialized = True
        
    return calibration_engine_instance

# --- Graceful Failsafe Recovery Layer (Condition 1) ---
def get_emergency_failsafe_response(raw_query):
    query_lower = str(raw_query).lower()
    
    # Scanning emergency phrases
    cardiac_terms = ["chest pain", "chest pressure", "crushing chest pain", "radiating pain to left arm"]
    neuro_terms = ["facial drooping", "slurred speech", "seizure", "collapse", "sudden weakness", "sudden vision loss"]
    gi_terms = ["coughing blood", "black stool"]
    
    triage_emergency = False
    recommended_doctor = "General Physician"
    doc_reason = [
        "Failsafe triage backup activated.",
        "System degraded gracefully to emergency keywords scanning."
    ]
    
    has_cardiac = any(t in query_lower for t in cardiac_terms)
    has_neuro = any(t in query_lower for t in neuro_terms)
    has_gi = any(t in query_lower for t in gi_terms)
    
    if has_cardiac:
        triage_emergency = True
        recommended_doctor = "Cardiologist"
        doc_reason.append("EMERGENCY ROUTING: Chest distress keywords scan indicates immediate Cardiologist care.")
    elif has_neuro:
        triage_emergency = True
        recommended_doctor = "Neurologist"
        doc_reason.append("EMERGENCY ROUTING: Acute neurological keywords scan indicates immediate Neurologist care.")
    elif has_gi:
        triage_emergency = True
        recommended_doctor = "Gastroenterologist"
        doc_reason.append("CRITICAL ROUTING: Bleeding flags scan indicates Gastroenterologist care.")
    else:
        doc_reason.append("Safe GP routing indicated for general diagnostic checkup.")

    return {
        "matches": [
            {
                "Possible_Disease": "General constitutional discomfort",
                "Confidence": "15.0%",
                "Confidence_Band": "Low Confidence",
                "Specialist": recommended_doctor,
                "Emergency_Level": "critical" if triage_emergency else "low",
                "Reasons": {
                    "warning": "System operating in fail-safe diagnostic bypass mode."
                },
                "Clinical_Mimics": [],
                "Family": "Constitutional"
            }
        ],
        "recommendedDoctor": recommended_doctor,
        "doctorReason": doc_reason,
        "triageEmergency": triage_emergency,
        "safetyBackupTriggered": True,
        "status": "fallback"
    }

# --- General Helper Utilities ---
def get_age_group(age):
    try:
        age_int = int(age)
        if age_int < 18:
            return "Child"
        elif age_int < 60:
            return "Adult"
        else:
            return "Elderly"
    except (ValueError, TypeError):
        return None

def extract_keywords_and_symptoms(symptom_str, feeling_str, notes_str):
    detected_keywords = set()
    mapped_dataset_symptoms = set()
    
    combined_text = f"{symptom_str or ''} {feeling_str or ''} {notes_str or ''}".lower()
    
    for dataset_symptom, keywords in SYMPTOM_MAPPING.items():
        for kw in keywords:
            if kw in combined_text:
                detected_keywords.add(kw)
                mapped_dataset_symptoms.add(dataset_symptom)
                
    if symptom_str:
        for part in symptom_str.split(","):
            part_cleaned = part.strip().lower()
            if part_cleaned:
                detected_keywords.add(part_cleaned)
                if part_cleaned in SYMPTOM_MAPPING:
                    mapped_dataset_symptoms.add(part_cleaned)
                    
    return list(detected_keywords), list(mapped_dataset_symptoms)

def generate_clinical_flags(detected_keywords, mapped_dataset_symptoms, medical_history, age, sex, severity):
    clinical_flags = {
        "cardiac_emergency": False,
        "neurological_emergency": False,
        "gynecology_related": False,
        "respiratory_related": False,
    }
    
    history_str = " ".join([str(h) for h in medical_history]).lower()
    keywords_lower = [k.lower() for k in detected_keywords]
    sex_lower = str(sex).lower() if sex else ""
    severity_lower = str(severity).lower() if severity else ""
    
    try:
        age_int = int(age) if age else 0
    except (ValueError, TypeError):
        age_int = 0

    respiratory_indicators = ["asthma", "copd", "bronchitis", "runny nose", "cough", "breathlessness", "shortness of breath", "wheezing", "dyspnea", "respiratory"]
    has_resp_ind = any(ind in keywords_lower or ind in history_str for ind in respiratory_indicators)
    if has_resp_ind or "runny nose" in mapped_dataset_symptoms:
        clinical_flags["respiratory_related"] = True
        
    actual_chest_pain_keywords = ["chest pain", "angina", "chest tightness", "chest pressure"]
    has_actual_chest_pain = any(kw in keywords_lower for kw in actual_chest_pain_keywords)
    cardiac_indicators = ["sweating", "shortness of breath", "breathlessness", "dyspnea", "nausea", "palpitations"]
    has_cardiac_ind = any(ind in keywords_lower for ind in cardiac_indicators)
    has_cardiac_history = any(h in history_str for h in ["heart", "cardiac", "angina", "high blood pressure", "hypertension", "hbp"])
    
    if has_actual_chest_pain or ("chest pain" in mapped_dataset_symptoms and not clinical_flags["respiratory_related"]):
        if has_cardiac_ind or has_cardiac_history or age_int > 50 or severity_lower in ["severe", "very severe"]:
            clinical_flags["cardiac_emergency"] = True
            
    has_headache = "headache" in mapped_dataset_symptoms or "headache" in keywords_lower or "migraine" in keywords_lower
    neuro_indicators = ["stiff neck", "confusion", "slurred speech", "numbness", "weakness", "vision loss", "double vision", "blurred vision"]
    has_neuro_ind = any(ind in keywords_lower for ind in neuro_indicators)
    if has_headache:
        if has_neuro_ind or severity_lower in ["severe", "very severe"]:
            clinical_flags["neurological_emergency"] = True
            
    has_gyne_ind = any(ind in keywords_lower or ind in history_str for ind in ["pelvic pain", "pelvic", "pcod", "pcos", "ovarian", "pregnancy", "menstrual", "periods", "bloating", "uterus", "vagina"])
    if sex_lower == "female" and has_gyne_ind:
        clinical_flags["gynecology_related"] = True
        
    return clinical_flags

def recommend_doctor(clinical_flags, detected_keywords, mapped_dataset_symptoms, medical_history, age, sex, top_disease=None, db_specialist=None):
    doctor = "General Physician"
    reasons = []
    
    history_str = " ".join([str(h) for h in medical_history]).lower()
    keywords_lower = [k.lower() for k in detected_keywords]
    
    if clinical_flags.get("cardiac_emergency"):
        doctor = "Cardiologist"
        reasons.append("Emergency triage: Acute chest pain with cardiovascular risk factors indicates immediate cardiologist evaluation")
        return doctor, reasons
        
    if clinical_flags.get("neurological_emergency"):
        doctor = "Neurologist"
        reasons.append("Emergency triage: Severe headache with neurological indicators indicates immediate neurological evaluation")
        return doctor, reasons
        
    if clinical_flags.get("gynecology_related"):
        doctor = "Gynecologist"
        reasons.append("Specialist routing: Reproductive health profile and gynecological symptom indicators")
        return doctor, reasons
 
    if clinical_flags.get("respiratory_related") and ("breathlessness" in keywords_lower or "shortness of breath" in keywords_lower or "asthma" in history_str or "copd" in history_str):
        doctor = "Pulmonologist"
        reasons.append("Specialist routing: Respiratory distress or chronic pulmonary history indicates pulmonology consultation")
        return doctor, reasons

    has_gi_symptom = any(k in keywords_lower for k in ["abdominal pain", "abdominal", "stomach", "vomiting", "diarrhea", "nausea", "gastritis", "appendicitis"])
    if has_gi_symptom:
        doctor = "Gastroenterologist"
        reasons.append("Gastrointestinal context: Abdominal symptoms indicate Gastroenterologist evaluation")
        return doctor, reasons

    has_joint_symptom = any(k in keywords_lower for k in ["knee pain", "joint pain", "back pain", "arthritis", "stiffness", "soreness", "bone", "spine"])
    has_ortho_history = any(h in history_str for h in ["arthritis", "osteoarthritis", "rheumatoid", "joint", "back injury"])
    if has_joint_symptom or has_ortho_history:
        doctor = "Orthopedic Specialist"
        reasons.append("Musculoskeletal context: Joint pain or history of arthritis indicates orthopedic evaluation")
        return doctor, reasons

    if top_disease:
        disease_lower = top_disease.lower()
        if "arthritis" in disease_lower or "osteoarthritis" in disease_lower or "rheumatoid" in disease_lower:
            doctor = "Orthopedic Specialist"
            reasons.append("Joint-related symptoms aligning with orthopedic specialist profile")
            return doctor, reasons
        elif "migraine" in disease_lower or "stroke" in disease_lower or "neuropathy" in disease_lower:
            doctor = "Neurologist"
            reasons.append("Neurological symptom correlation identified")
            return doctor, reasons
        elif "pcos" in disease_lower or "ovarian" in disease_lower or "pregnancy" in disease_lower or "endometriosis" in disease_lower or "pcod" in disease_lower:
            doctor = "Gynecologist"
            reasons.append("Relates to reproductive health profile")
            return doctor, reasons
        elif "asthma" in disease_lower or "copd" in disease_lower or "bronchitis" in disease_lower:
            doctor = "Pulmonologist"
            reasons.append("Respiratory health context detected")
            return doctor, reasons
        elif "rash" in disease_lower or "dermatitis" in disease_lower or "eczema" in disease_lower or "psoriasis" in disease_lower:
            doctor = "Dermatologist"
            reasons.append("Dermatological/skin-related presentation")
            return doctor, reasons
        elif "kidney stone" in disease_lower or "uti" in disease_lower or "renal" in disease_lower:
            doctor = "Urologist"
            reasons.append("Urological or urinary tract profile matches symptoms")
            return doctor, reasons
        elif "anxiety" in disease_lower or "depression" in disease_lower or "panic" in disease_lower:
            doctor = "Psychiatrist"
            reasons.append("Mental health or neuropsychiatric correlation")
            return doctor, reasons
        elif "chest pain" in disease_lower or "heart" in disease_lower or "coronary" in disease_lower or "angina" in disease_lower:
            doctor = "Cardiologist"
            reasons.append("Cardiovascular or heart-related symptoms")
            return doctor, reasons

    if db_specialist:
        db_spec_lower = db_specialist.lower()
        if "neurologist" in db_spec_lower or "neurosurgeon" in db_spec_lower:
            doctor = "Neurologist"
            reasons.append("Matched neurological conditions in clinical database")
        elif "primary care" in db_spec_lower:
            doctor = "General Physician"
            reasons.append("General triage indicates primary care physician evaluation")
        elif "orthopedic" in db_spec_lower or "sports medicine" in db_spec_lower or "physiatrist" in db_spec_lower:
            doctor = "Orthopedic Specialist"
            reasons.append("Corresponds to musculoskeletal system conditions")
        elif "gastroenterologist" in db_spec_lower or "proctologist" in db_spec_lower:
            doctor = "Gastroenterologist"
            reasons.append("Matches gastrointestinal disease profiles")
        elif "rheumatologist" in db_spec_lower:
            doctor = "Rheumatologist"
            reasons.append("Corresponds to autoimmune and inflammatory joint conditions")
        elif "cardiologist" in db_spec_lower:
            doctor = "Cardiologist"
            reasons.append("Matches cardiac and cardiovascular system patterns")
        elif "ophthalmologist" in db_spec_lower:
            doctor = "Ophthalmologist"
            reasons.append("Relates to ophthalmic and eye conditions")
        elif "dermatologist" in db_spec_lower:
            doctor = "Dermatologist"
            reasons.append("Corresponds to dermatological and skin diseases")
        elif "ent" in db_spec_lower:
            doctor = "ENT Specialist"
            reasons.append("Matches ear, nose, and throat disease profiles")
        elif "pulmonologist" in db_spec_lower:
            doctor = "Pulmonologist"
            reasons.append("Corresponds to pulmonary and respiratory conditions")
        elif "endocrinologist" in db_spec_lower:
            doctor = "Endocrinologist"
            reasons.append("Matches endocrine system and hormone disease profiles")
        elif "allergist" in db_spec_lower:
            doctor = "Allergist / Immunologist"
            reasons.append("Corresponds to allergic reaction and immune response conditions")
        elif "surgeon" in db_spec_lower:
            doctor = "Surgeon"
            reasons.append("Condition may warrant surgical consultation")
        elif "pediatrician" in db_spec_lower:
            doctor = "Pediatrician"
            reasons.append("Age-specific matches indicate pediatric consultation")
        else:
            doctor = db_specialist
            reasons.append(f"Direct match with specialist type: {db_specialist}")

    if doctor == "General Physician":
        reasons.append("Recommended for initial diagnostic triage and guidance")

    return doctor, reasons

# --- Global Context Hooks for Request Audits ---
@app.before_request
def generate_request_audits():
    g.audit_id = f"aud-{uuid.uuid4()}"
    g.trace_id = f"trc-{uuid.uuid4()}"
    g.start_time = time.time()

# --- Custom Safe JSON Exception Handlers (Condition 7) ---

@app.after_request
def record_metrics(response):
    # Compute latency
    elapsed = time.time() - getattr(g, 'start_time', time.time())
    endpoint = request.path
    method = request.method
    status_code = response.status_code
    mode = 'fallback' if getattr(g, 'fallback', False) else 'normal'
    REQUEST_COUNT.labels(endpoint=endpoint, method=method, status_code=str(status_code), mode=mode).inc()
    REQUEST_LATENCY.labels(endpoint=endpoint, method=method, mode=mode).observe(elapsed)
    # Additional counters set in predict logic
    return response

# Prometheus metrics endpoint
@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

@app.errorhandler(400)
def bad_request(error):
    audit_id = getattr(g, "audit_id", "aud-unknown")
    return jsonify({
        "error": "Bad Request",
        "message": "The request payload was malformed or failed validation checks.",
        "audit_id": audit_id
    }), 400

@app.errorhandler(404)
def not_found(error):
    audit_id = getattr(g, "audit_id", "aud-unknown")
    return jsonify({
        "error": "Not Found",
        "message": "The requested resource could not be found.",
        "audit_id": audit_id
    }), 404

@app.errorhandler(408)
def request_timeout(error):
    audit_id = getattr(g, "audit_id", "aud-unknown")
    return jsonify({
        "error": "Request Timeout",
        "message": "The request took too long to complete.",
        "audit_id": audit_id
    }), 408

@app.errorhandler(413)
def payload_too_large(error):
    audit_id = getattr(g, "audit_id", "aud-unknown")
    return jsonify({
        "error": "Payload Too Large",
        "message": "The uploaded payload exceeds the secure 1MB size cap limit.",
        "audit_id": audit_id
    }), 413

@app.errorhandler(429)
def too_many_requests(error):
    audit_id = getattr(g, "audit_id", "aud-unknown")
    return jsonify({
        "error": "Too Many Requests",
        "message": "API request rate limit exceeded. Please retry in a few moments.",
        "audit_id": audit_id
    }), 429

@app.errorhandler(500)
def internal_server_error(error):
    audit_id = getattr(g, "audit_id", "aud-unknown")
    return jsonify({
        "error": "Internal Server Error",
        "message": "An internal system error occurred. Secure routing degrades safely.",
        "audit_id": audit_id
    }), 500

# --- Health Check & Subsystem Diagnostic Readiness Endpoint (Condition 6) ---
@app.route("/health", methods=["GET"])
def health():
    status = "healthy"
    details = {
        "clinical_engine": "ready",
        "ml_model": "ready",
        "semantic_normalizer": "ready",
        "dataset_integrity": "passed",
        "epidemiology_data": "ready"
    }
    
    # 1. Check CSV Readability
    if not os.path.exists("disease_symptoms.csv"):
        details["dataset_integrity"] = "missing_csv"
        status = "degraded"
    else:
        try:
            pd.read_csv("disease_symptoms.csv", nrows=5)
        except Exception:
            details["dataset_integrity"] = "corrupted_csv"
            status = "degraded"
            
    # 2. Check Semantic Index Readiness
    if not os.path.exists("data/symptoms/symptom_lookup_index.json"):
        details["semantic_normalizer"] = "missing_index_map"
        status = "degraded"
    else:
        try:
            with open("data/symptoms/symptom_lookup_index.json", "r", encoding="utf-8") as f:
                json.load(f)
        except Exception:
            details["semantic_normalizer"] = "corrupted_index_map"
            status = "degraded"

    # 3. Check ML model
    if not os.path.exists("ml_random_forest.pkl"):
        details["ml_model"] = "missing_pickle"
        status = "degraded"
        
    # 4. Check Epidemiology Database
    if not os.path.exists("data/diseases/epidemiology_profiles.json"):
        details["epidemiology_data"] = "missing_profiles"
        status = "degraded"
    else:
        try:
            with open("data/diseases/epidemiology_profiles.json", "r", encoding="utf-8") as f:
                json.load(f)
        except Exception:
            details["epidemiology_data"] = "corrupted_profiles"
            status = "degraded"

    # 5. Check Calibration Engine Lazy Loader
    engine_inst = get_calibration_engine()
    if not engine_inst:
        details["clinical_engine"] = "loading_failure"
        status = "degraded"
        
    status_code = 200 if status == "healthy" else 503
    return jsonify({
        "status": status,
        "details": details,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }), status_code

# --- Standard Home Route ---
@app.route("/")
def home():
    return render_template("index.html")

# --- Frontend Page Routes (Flask template serving — preserves all JS navigation) ---
# These routes allow window.location.href = 'bodyparts.html' etc. to resolve correctly
# when the app is served through Flask instead of opened as a static file.

@app.route("/bodyparts.html")
def page_bodyparts():
    return render_template("bodyparts.html")

@app.route("/subbodyparts.html")
def page_subbodyparts():
    return render_template("subbodyparts.html")

@app.route("/symptoms.html")
def page_symptoms():
    return render_template("symptoms.html")

@app.route("/additional-info.html")
def page_additional_info():
    return render_template("additional-info.html")

@app.route("/prediction-result.html")
def page_prediction_result():
    return render_template("prediction-result.html")

@app.route("/detailed-analysis.html")
def page_detailed_analysis():
    return render_template("detailed-analysis.html")

# --- Primary Predict Diagnostics Endpoint (Condition 1, 2, 3, 5, 7, 9) ---
@app.route("/predict", methods=["POST"])
@rate_limit_protect
def predict():
    audit_id = g.audit_id
    trace_id = g.trace_id
    client_ip = request.remote_addr or "127.0.0.1"
    
    symptom_raw = None
    try:
        if not request.is_json:
            return jsonify({
                "error": "Bad Request",
                "message": "Request must contain a valid JSON payload.",
                "audit_id": audit_id
            }), 400

        data = request.json
        symptom_raw = data.get("symptom")

        if not symptom_raw:
            return jsonify({
                "error": "Bad Request",
                "message": "Symptom data is a mandatory field.",
                "audit_id": audit_id
            }), 400

        # Input Sanitization protecting clinical keywords (Condition 5)
        symptom_str = sanitize_clinical_input(symptom_raw)
        body_part = sanitize_clinical_input(data.get("bodyPart"))
        sub_body_part = sanitize_clinical_input(data.get("subBodyPart"))
        feeling = sanitize_clinical_input(data.get("feeling"))
        severity = sanitize_clinical_input(data.get("severity"))
        frequency = sanitize_clinical_input(data.get("frequency"))
        duration = sanitize_clinical_input(data.get("duration"))
        additional_notes_raw = data.get("additionalNotes")
        additional_notes = sanitize_clinical_input(additional_notes_raw)
        
        # Medical History list safe extraction
        medical_history = []
        if data.get("medicalHistory") and isinstance(data.get("medicalHistory"), list):
            for h in data.get("medicalHistory"):
                medical_history.append(sanitize_clinical_input(str(h)))
                
        age = data.get("age")
        gender = sanitize_clinical_input(data.get("sex") or data.get("gender"))
        # Extract name for patient logging only — NOT used in any prediction logic
        patient_name = sanitize_clinical_input(data.get("name") or data.get("patientName") or "")
        
        # Safe anonymized notes analysis (Condition 3)
        safe_note_summary = platform_logging.anonymize_notes(additional_notes_raw)
        
        # Central Config & Feature Flag rollback controls (Condition 2 & 10)
        use_advanced = settings.FEATURE_FLAGS.get("USE_HYBRID_CALIBRATION_ENGINE", True)
        cal_engine = get_calibration_engine() if use_advanced else None
        
        if use_advanced and cal_engine:
            # --- Advanced calibrated clinical pathway ---
            patient_payload = {
                "symptom": symptom_str,
                "bodyPart": body_part,
                "subBodyPart": sub_body_part,
                "feeling": feeling,
                "severity": severity,
                "frequency": frequency,
                "duration": duration,
                "medicalHistory": medical_history,
                "additionalNotes": additional_notes,
                "age": age,
                "sex": gender
            }
            
            reason_res = cal_engine.reason(patient_payload)
            matches = reason_res.get("matches", [])
            recommended_doctor = reason_res.get("recommendedDoctor", "General Physician")
            doctor_reason = reason_res.get("doctorReason", [])
            triage_emergency = reason_res.get("triageEmergency", False)
            safety_override = reason_res.get("safetyBackupTriggered", False)
            
            # Log any conflict overrides (Condition 11)
            if safety_override:
                top_match_d = matches[0]["Possible_Disease"] if matches else "Unknown"
                platform_logging.log_ml_conflict(
                    audit_id, trace_id,
                    clinical_disease=top_match_d,
                    ml_disease="ML Disagreement Override",
                    resolved_disease=top_match_d,
                    safety_deduction_applied=True
                )
                # Increment ML disagreement metric
                ML_DISAGREEMENT.labels(endpoint="/predict").inc()
                
            # Log emergency escalations (Condition 11)
            if triage_emergency:
                platform_logging.log_emergency_escalation(
                    audit_id, trace_id,
                    normalized_symptoms=list(reason_res.get("extracted_symptoms", [])),
                    specialist=recommended_doctor,
                    emergency_level="critical"
                )
                # Increment emergency escalation metric
                EMERGENCY_ESCALATIONS.labels(endpoint="/predict").inc()
                
            ai_response = "Advanced diagnostics executed safely. Please consult your physician directly."
            response_payload = {
                "matches": matches,
                "ai_analysis": ai_response,
                "recommendedDoctor": recommended_doctor,
                "doctorReason": doctor_reason
            }
        else:
            # --- Backward compatible original CSV pathway (Condition 2 & 13) ---
            detected_keywords, mapped_dataset_symptoms = extract_keywords_and_symptoms(symptom_str, feeling, additional_notes)
            
            if semantic_normalizer:
                combined_text = f"{symptom_str or ''} {feeling or ''} {additional_notes or ''}".lower()
                norm_result = semantic_normalizer.extract_symptoms(combined_text)
                norm_extracted = norm_result.get("extracted_symptoms", [])
                
                for res in norm_extracted:
                    canon = res["canonical_symptom"]
                    phrase = res["original_phrase"]
                    detected_keywords.append(canon)
                    detected_keywords.append(phrase)
                    
                    mapped_cat = None
                    if res["confidence"] in ["high", "moderate"]:
                        if canon in ["chest pain", "palpitations", "chest pressure", "heart skipping beats", "slow heart rate", "rapid heart rate", "swelling of ankles", "cold sweats"]:
                            mapped_cat = "chest pain"
                        elif canon in ["shortness of breath", "cough", "wheezing", "coughing blood", "chest tightness", "stridor", "rapid breathing"]:
                            if canon in ["shortness of breath", "chest tightness"]:
                                mapped_cat = "chest pain"
                            else:
                                mapped_cat = "runny nose"
                        elif canon in ["headache", "facial drooping", "slurred speech", "seizures", "fainting", "neck stiffness", "confusion", "sudden weakness", "memory loss", "tremor", "loss of balance", "tingling sensation", "numbness"]:
                            mapped_cat = "headache"
                        elif canon in ["abdominal pain", "nausea", "vomiting", "diarrhea", "black stool", "constipation", "bloating", "heartburn", "difficulty swallowing", "blood in stool", "yellow skin or eyes", "loss of appetite", "indigestion", "pelvic pain", "menstrual irregularity", "heavy menstrual bleeding", "missed period", "vaginal discharge", "painful intercourse", "vaginal itching", "severe menstrual cramps", "painful urination", "frequent urination", "blood in urine", "urinary urgency", "inability to urinate", "weak urine flow", "flank pain", "testicular pain", "cloudy urine"]:
                            mapped_cat = "abdominal pain"
                        elif canon in ["back pain", "neck pain", "shoulder pain", "muscle aches"]:
                            mapped_cat = "back pain"
                        elif canon in ["knee pain", "joint stiffness", "hip pain", "joint swelling", "limited range of motion", "muscle weakness"]:
                            mapped_cat = "knee pain"
                        elif canon in ["rash", "hives", "blisters", "skin peeling", "bruising", "redness of skin", "hair loss", "nail changes"]:
                            mapped_cat = "rash"
                        elif canon in ["itching"]:
                            mapped_cat = "itching"
                        elif canon in ["blurred vision", "double vision", "sensitivity to light", "loss of vision", "red eyes", "dry eyes"]:
                            mapped_cat = "blurred vision"
                        elif canon in ["sore throat", "ear pain", "hearing loss", "ringing in ears", "nasal discharge", "hoarse voice", "sinus pressure", "difficulty speaking"]:
                            mapped_cat = "runny nose"
                    if mapped_cat:
                        mapped_dataset_symptoms.append(mapped_cat)
                
                detected_keywords = list(set(detected_keywords))
                mapped_dataset_symptoms = list(set(mapped_dataset_symptoms))
                
            clinical_flags = generate_clinical_flags(detected_keywords, mapped_dataset_symptoms, medical_history, age, gender, severity)
            
            if semantic_normalizer:
                for res in norm_extracted:
                    if res.get("is_emergency") and res.get("confidence") == "high":
                        canon = res["canonical_symptom"]
                        if canon in ["chest pain", "chest pressure", "palpitations"]:
                            clinical_flags["cardiac_emergency"] = True
                        elif canon in ["facial drooping", "slurred speech", "seizures", "fainting", "neck stiffness", "confusion", "sudden weakness", "numbness"]:
                            clinical_flags["neurological_emergency"] = True
                            
            gyne_matches = []
            if clinical_flags.get("gynecology_related"):
                gyne_matches.append({
                    "Possible_Disease": "Polycystic Ovary Syndrome (PCOS / PCOD)",
                    "Disease": "Polycystic Ovary Syndrome (PCOS / PCOD)",
                    "disease": "Polycystic Ovary Syndrome (PCOS / PCOD)",
                    "Pain_Severity": severity or "Moderate",
                    "Severity": severity or "Moderate",
                    "severity": severity or "Moderate",
                    "Specialist": "Gynecologist",
                    "Recommended Doctor": "Gynecologist",
                    "doctor": "Gynecologist",
                    "confidence": 88,
                    "Confidence": 88,
                    "reasons": ["Matches female patient demographic", "Correlates with reported PCOD/PCOS medical history", "Refers to pelvic region pain indicators"],
                    "reason": ["Matches female patient demographic", "Correlates with reported PCOD/PCOS medical history", "Refers to pelvic region pain indicators"]
                })
                
            diseases = []
            if not df.empty and mapped_dataset_symptoms:
                symptoms_lower = [s.lower() for s in mapped_dataset_symptoms]
                matched_df = df[df['Symptom'].str.lower().isin(symptoms_lower)].copy()
                
                severity_str = severity.lower() if severity else None
                frequency_str = frequency.lower() if frequency else None
                duration_str = duration.lower() if duration else None
                gender_str = gender.lower() if gender else None
                age_group_str = get_age_group(age) if age else None
                
                grouped_diseases = matched_df.groupby("Possible_Disease")
                disease_scores = []
                
                for disease_name, group in grouped_diseases:
                    best_row_score = -9999
                    best_row = None
                    best_reasons = []
                    disease_supported = set()
                    specialist = "General Physician"
                    
                    for _, row in group.iterrows():
                        specialist = row.get("Specialist", "General Physician")
                        if pd.notna(row.get('Symptom')):
                            disease_supported.add(str(row['Symptom']).lower())
                        if pd.notna(row.get('Associated_Symptoms')):
                            for s in str(row['Associated_Symptoms']).split(','):
                                disease_supported.add(s.strip().lower())
                        if pd.notna(row.get('Symptom_Combination')):
                            for s in str(row['Symptom_Combination']).split(','):
                                disease_supported.add(s.strip().lower())
                                
                        score = 25
                        reasons = [f"Matches reported symptom: {row.get('Symptom')}"]
                        
                        if body_part:
                            row_body_part = str(row.get("Main_Body_Part", "")).lower()
                            if body_part.lower() in row_body_part or row_body_part in body_part.lower():
                                score += 20
                                reasons.append("Matches body region")
                            else:
                                score -= 10
                                
                        if sub_body_part:
                            row_organ = str(row.get("Organ", "")).lower()
                            row_location = str(row.get("Exact_Location", "")).lower()
                            if sub_body_part.lower() in row_organ or sub_body_part.lower() in row_location:
                                score += 15
                                reasons.append("Matches exact location")
                                
                        if gender_str:
                            is_male = row.get("Is_Male")
                            is_female = row.get("Is_Female")
                            try:
                                is_male_val = int(float(is_male)) if pd.notna(is_male) else 0
                            except (ValueError, TypeError):
                                is_male_val = 0
                            try:
                                is_female_val = int(float(is_female)) if pd.notna(is_female) else 0
                            except (ValueError, TypeError):
                                is_female_val = 0
                                
                            if gender_str == "male":
                                if is_male_val == 1:
                                    score += 15
                                    reasons.append("Gender relevance")
                                elif is_female_val == 1 and is_male_val == 0:
                                    score -= 25
                                    reasons.append("Condition typically affects females")
                            elif gender_str == "female":
                                if is_female_val == 1:
                                    score += 15
                                    reasons.append("Gender relevance")
                                elif is_male_val == 1 and is_female_val == 0:
                                    score -= 25
                                    reasons.append("Condition typically affects males")
                                    
                        if age_group_str:
                            row_age_group = row.get("Age_Group")
                            if pd.notna(row_age_group):
                                if age_group_str.lower() == str(row_age_group).lower():
                                    score += 10
                                    reasons.append(f"Age group relevance ({age_group_str})")
                                else:
                                    score -= 10
                                    
                        if severity_str:
                            mapped_severity = SEVERITY_MAP.get(severity_str)
                            row_severity = str(row.get("Pain_Severity", "")).lower()
                            if mapped_severity and mapped_severity == row_severity:
                                score += 10
                                reasons.append(f"Severity matches clinical pattern ({severity})")
                                
                        if frequency_str:
                            mapped_frequency = FREQUENCY_MAP.get(frequency_str)
                            row_frequency = str(row.get("Frequency", "")).lower()
                            if mapped_frequency and mapped_frequency == row_frequency:
                                score += 10
                                reasons.append(f"Frequency relevance ({frequency})")
                                
                        if duration_str:
                            mapped_duration = DURATION_MAP.get(duration_str)
                            row_duration = str(row.get("Duration", "")).lower()
                            if mapped_duration and mapped_duration != "chronic" and mapped_duration == row_duration:
                                score += 10
                                reasons.append("Duration matches clinical pattern")
                            row_acute_chronic = str(row.get("Acute_Chronic", "")).lower()
                            is_chronic_duration = duration_str in ["more than 1 month", "long term / chronic"]
                            if is_chronic_duration and row_acute_chronic == "chronic":
                                score += 15
                                reasons.append("Matches chronic duration profile")
                            elif not is_chronic_duration and row_acute_chronic == "acute":
                                score += 10
                                reasons.append("Matches acute duration profile")
                                
                        if medical_history and isinstance(medical_history, list):
                            history_col = str(row.get("Patient_History", "")).lower()
                            conditions_col = str(row.get("Chronic_Conditions", "")).lower()
                            matched_histories = []
                            for cond in medical_history:
                                cond_lower = cond.lower()
                                if cond_lower != "none" and (cond_lower in history_col or cond_lower in conditions_col):
                                    score += 15
                                    matched_histories.append(cond)
                            if matched_histories:
                                reasons.append(f"Medical history relevance ({', '.join(matched_histories)})")
                                
                        if score > best_row_score:
                            best_row_score = score
                            best_row = row
                            best_reasons = reasons
                            
                    matched_symptoms_count = sum(1 for kw in detected_keywords if kw in disease_supported)
                    if matched_symptoms_count > 1:
                        combo_bonus = (matched_symptoms_count - 1) * 35
                        best_row_score += combo_bonus
                        best_reasons.append(f"Multi-symptom bonus: Matches {matched_symptoms_count} clinical indicators")
                        
                    is_cardiac_disease = any(x in disease_name.lower() for x in ["myocardial", "infarction", "angina", "coronary", "heart"])
                    is_neuro_disease = any(x in disease_name.lower() for x in ["stroke", "migraine", "meningitis", "headache"])
                    
                    if clinical_flags.get("cardiac_emergency") and is_cardiac_disease:
                        best_row_score += 250
                        best_reasons.append("EMERGENCY LEVEL BOOST: Severe cardiac emergency profile matching chest distress")
                    elif clinical_flags.get("neurological_emergency") and is_neuro_disease:
                        best_row_score += 250
                        best_reasons.append("EMERGENCY LEVEL BOOST: Severe neurological emergency profile matching head distress")
                        
                    if "osteoporosis" in history_str and "back pain" in mapped_dataset_symptoms:
                        if "fracture" in disease_name.lower() or "vertebral" in disease_name.lower():
                            best_row_score += 30
                            best_reasons.append("CLINICAL CORRELATION: Osteoporosis history with back pain adds modest boost for fracture risk")
                            
                    if "back pain" in mapped_dataset_symptoms:
                        if any(kw in disease_name.lower() for kw in ["arthritis", "spondylitis"]):
                            best_row_score += 70
                            best_reasons.append("MUSCULOSKELETAL BOOST: Back pain with potential arthritis/spondylitis matches disease profile")
                            
                    if clinical_flags.get("respiratory_related"):
                        is_resp_disease = any(x in disease_name.lower() for x in ["asthma", "rhinitis", "bronchitis", "copd", "allergy", "allergic"])
                        if is_resp_disease:
                            best_row_score += 120
                            best_reasons.append("Respiratory profile match: Boosted based on respiratory symptoms and history context")
                            
                    try:
                        base_prob = int(float(best_row.get("Disease_Probability", 50))) if pd.notna(best_row.get("Disease_Probability")) else 50
                    except (ValueError, TypeError):
                        base_prob = 50
                        
                    context_bonus = best_row_score - 25
                    final_confidence = base_prob + int(context_bonus * 0.5)
                    final_confidence = min(max(final_confidence, 10), 98)
                    
                    row_dict = best_row.fillna("").to_dict()
                    row_dict["Possible_Disease"] = disease_name
                    row_dict["Disease"] = disease_name
                    row_dict["disease"] = disease_name
                    row_dict["Severity"] = row_dict.get("Pain_Severity", "")
                    row_dict["severity"] = row_dict.get("Pain_Severity", "")
                    row_dict["Recommended Doctor"] = specialist
                    row_dict["doctor"] = specialist
                    row_dict["confidence"] = final_confidence
                    row_dict["Confidence"] = final_confidence
                    row_dict["reasons"] = best_reasons
                    row_dict["reason"] = best_reasons
                    row_dict["context_score"] = best_row_score
                    
                    disease_scores.append(row_dict)
                    
                disease_scores.sort(key=lambda x: (x["context_score"], x["confidence"]), reverse=True)
                diseases = disease_scores[:5]
                
            if gyne_matches:
                diseases = gyne_matches + [d for d in diseases if d["Possible_Disease"] != gyne_matches[0]["Possible_Disease"]]
                diseases = diseases[:5]
                
            for d in diseases:
                d.pop("context_score", None)
                
            low_confidence = False
            advisory_msg = ""
            
            if not diseases or all(d.get("confidence", 0) < 40 for d in diseases):
                low_confidence = True
                advisory_msg = "No strong clinical match identified from current symptoms."
                
            ai_response = "Diagnostics executed safely. Please consult your physician directly."
            if low_confidence:
                ai_response = f"{advisory_msg} {ai_response}"
                
            top_d = diseases[0] if diseases else None
            top_disease = top_d.get("Possible_Disease") if top_d else None
            db_specialist = top_d.get("Specialist") if top_d else None
            
            rec_doctor, doc_reasons = recommend_doctor(
                clinical_flags, 
                detected_keywords, 
                mapped_dataset_symptoms, 
                medical_history, 
                age, 
                gender, 
                top_disease, 
                db_specialist
            )
            
            if low_confidence and not (clinical_flags.get("cardiac_emergency") or clinical_flags.get("neurological_emergency") or clinical_flags.get("gynecology_related")):
                rec_doctor = "General Physician"
                doc_reasons = [advisory_msg, "Recommended General Physician for safe initial triage."]
                
            response_payload = {
                "matches": diseases,
                "ai_analysis": ai_response,
                "recommendedDoctor": rec_doctor,
                "doctorReason": doc_reasons
            }

        # Format and send headers
        latency_ms = (time.time() - g.start_time) * 1000.0
        platform_logging.log_request_event(
            audit_id, trace_id, client_ip, "POST", "/predict", 200, latency_ms
        )

        # ── Extract top match data (shared by AI fallback + patient logger) ──────
        _top_matches    = response_payload.get("matches") or []
        _top_match      = _top_matches[0] if _top_matches else {}
        _top_disease    = (
            _top_match.get("Possible_Disease")
            or _top_match.get("Disease")
            or _top_match.get("disease")
            or "Not determined"
        )
        _top_conf       = (
            _top_match.get("Confidence")
            or _top_match.get("confidence")
            or ""
        )

        # ── AI Specialist Fallback (Phase 2) ──────────────────────────────────
        # Triggered ONLY when recommendedDoctor == "General Physician".
        # Provider-abstracted: OpenRouter default, Gemini/OpenAI future-ready.
        # Wrapped in try/except — AI failure NEVER affects prediction output.
        try:
            if ai_fallback and response_payload.get("recommendedDoctor") == "General Physician":
                _ai_result = ai_fallback.get_specialist_advice(
                    symptoms = symptom_str,
                    disease  = _top_disease,
                    severity = severity,
                    duration = duration,
                    age      = age,
                    gender   = gender,
                )
                if _ai_result:
                    response_payload["recommendedDoctor"]   = _ai_result.get("specialist", "General Physician")
                    response_payload["aiFallbackTriggered"] = True
                    response_payload["aiHealthTips"]        = _ai_result.get("health_tips",     [])
                    response_payload["aiWarningSigns"]      = _ai_result.get("warning_signs",   [])
                    response_payload["aiPreventionTips"]    = _ai_result.get("prevention_tips", [])
        except Exception:
            pass  # AI failure is intentionally swallowed
        # ── End AI fallback ───────────────────────────────────────────────────

        # ── Patient record logging (runs AFTER AI enrichment) ───────────────
        # Google Sheets receives the FINAL specialist (AI-enriched if fallback used).
        # Wrapped in try/except — a logging failure NEVER affects predictions.
        try:
            if patient_logger:
                # Extract disease names for top-3 predictions columns
                _pred_names = [
                    (
                        m.get("Possible_Disease")
                        or m.get("Disease")
                        or m.get("disease")
                        or ""
                    )
                    for m in _top_matches
                ]

                patient_logger.log_patient_record({
                    "name":                 patient_name,
                    "age":                  age,
                    "gender":               gender,
                    "body_part":            body_part,
                    "sub_body_part":        sub_body_part,
                    "feeling":              feeling,
                    "symptoms":             symptom_str,
                    "severity":             severity,
                    "frequency":            frequency,
                    "duration":             duration,
                    "medical_history":      medical_history,
                    "predictions":          _pred_names,        # list → PREDICTED 1/2/3
                    "suggested_specialist": response_payload.get("recommendedDoctor", "General Physician"),
                })
        except Exception:
            pass  # Logging failure is intentionally swallowed
        # ── End patient logging ───────────────────────────────────────────────

        resp = jsonify(response_payload)
        resp.headers["X-Audit-ID"] = audit_id
        resp.headers["X-Trace-ID"] = trace_id
        return resp

    except Exception as exc:
        # Failsafe fallback recovery (Condition 1 & 7)
        from werkzeug.exceptions import HTTPException
        if isinstance(exc, HTTPException):
            raise exc
            
        latency_ms = (time.time() - g.start_time) * 1000.0
        platform_logging.log_failsafe_event(
            audit_id, trace_id, f"Exception trapped: {exc}"
        )
        platform_logging.log_request_event(
            audit_id, trace_id, client_ip, "POST", "/predict", 200, latency_ms
        )
        
        fallback_res = get_emergency_failsafe_response(symptom_raw or "")
        
        resp = jsonify({
            "matches": fallback_res["matches"],
            "ai_analysis": "Safe diagnostic bypass active. Please consult a doctor immediately.",
            "recommendedDoctor": fallback_res["recommendedDoctor"],
            "doctorReason": fallback_res["doctorReason"]
        })
        resp.headers["X-Audit-ID"] = audit_id
        resp.headers["X-Trace-ID"] = trace_id
        return resp

if __name__ == "__main__":
    # Condition 12: Force DEBUG=False in production configurations
    app.run(debug=settings.DEBUG, threaded=True)