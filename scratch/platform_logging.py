import json
import logging
import time
import os
import hashlib
from datetime import datetime

# Central Observability Logging System (Condition 3, 11)

class StructuredJsonFormatter(logging.Formatter):
    def format(self, record):
        log_data = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage()
        }
        
        # Inject custom contextual attributes if passed
        if hasattr(record, "audit_id"):
            log_data["audit_id"] = record.audit_id
        if hasattr(record, "trace_id"):
            log_data["trace_id"] = record.trace_id
        if hasattr(record, "latency_ms"):
            log_data["latency_ms"] = record.latency_ms
        if hasattr(record, "details"):
            log_data["details"] = record.details
            
        return json.dumps(log_data)

# Setup Logger instance
logger = logging.getLogger("MEDICOVER_PLATFORM")
logger.setLevel(logging.INFO)

# File Handler
file_handler = logging.FileHandler("error.log", encoding="utf-8")
file_handler.setFormatter(StructuredJsonFormatter())
logger.addHandler(file_handler)

# Console Handler (Additive for local observability)
console_handler = logging.StreamHandler()
console_formatter = logging.Formatter("[%(levelname)s] (%(name)s) %(message)s")
console_handler.setFormatter(console_formatter)
logger.addHandler(console_handler)

# --- Privacy-Safe Utilities (Condition 3) ---

def hash_client_ip(ip_address):
    """
    MD5 hashes client IP addresses to isolate identifying network metrics in logs.
    """
    if not ip_address:
        return "unknown"
    return hashlib.md5(ip_address.encode("utf-8")).hexdigest()[:12]

def anonymize_notes(notes):
    """
    Analyzes patient text metadata without saving raw sensitive clinical descriptions in plain logs.
    """
    if not notes:
        return "None"
    word_count = len(notes.split())
    char_count = len(notes)
    # Never log the notes itself, log only its structural dimensions
    return f"masked_notes_length_{char_count}_words_{word_count}"

# --- Custom Log Dispatchers ---

def log_request_event(audit_id, trace_id, ip_address, method, path, status_code, latency_ms):
    """
    Audits general API hits, tracing audit parameters and latency measurements.
    """
    masked_ip = hash_client_ip(ip_address)
    logger.info(
        f"API Request processed: {method} {path} -> {status_code} ({latency_ms:.1f}ms)",
        extra={
            "audit_id": audit_id,
            "trace_id": trace_id,
            "latency_ms": round(latency_ms, 2),
            "details": {
                "client_ip_hash": masked_ip,
                "status_code": status_code,
                "path": path,
                "method": method
            }
        }
    )

def log_emergency_escalation(audit_id, trace_id, normalized_symptoms, specialist, emergency_level):
    """
    Dedicated audit tracker for critical emergency escalations (Stroke/MI/etc).
    """
    logger.warning(
        f"[EMERGENCY ESCALATION] Route established to {specialist} under {emergency_level} alert",
        extra={
            "audit_id": audit_id,
            "trace_id": trace_id,
            "details": {
                "symptoms_escalated": normalized_symptoms,
                "specialist_routed": specialist,
                "emergency_level": emergency_level,
                "escalation_event": True
            }
        }
    )

def log_ml_conflict(audit_id, trace_id, clinical_disease, ml_disease, resolved_disease, safety_deduction_applied):
    """
    Traces diagnostic conflicts where the supportive ML and the clinical engine differed.
    """
    logger.info(
        f"[DIAGNOSTIC CONFLICT] supportive ML preferred '{ml_disease}' while Clinical preferred '{clinical_disease}'",
        extra={
            "audit_id": audit_id,
            "trace_id": trace_id,
            "details": {
                "clinical_preference": clinical_disease,
                "ml_preference": ml_disease,
                "resolved_outcome": resolved_disease,
                "safety_cap_applied": safety_deduction_applied,
                "conflict_event": True
            }
        }
    )

def log_failsafe_event(audit_id, trace_id, error_message, fallback_doctor="General Physician"):
    """
    Audits execution exceptions and tracks fail-safe fallback degradations.
    """
    logger.critical(
        f"[FAILSAFE TRIGGERED] Engine exception logged: {error_message}",
        extra={
            "audit_id": audit_id,
            "trace_id": trace_id,
            "details": {
                "error_logged": error_message,
                "fallback_doctor": fallback_doctor,
                "failsafe_degradation": True
            }
        }
    )
