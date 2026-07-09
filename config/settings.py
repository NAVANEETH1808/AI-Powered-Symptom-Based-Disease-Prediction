import os

# Central Configuration Settings for MEDICOVER API Platform
# Satisfies Condition 10 (centralized configuration) & Condition 12 (debug mode isolation)

# 1. Environment & Flask Engine Settings
ENV = os.getenv("MEDICOVER_ENV", "production")
DEBUG = os.getenv("MEDICOVER_DEBUG", "False").lower() in ("true", "1")

# Force debug=False in production startup
if ENV == "production":
    DEBUG = False

# 2. Rate Limiting Configurations (Condition 4)
RATE_LIMIT_LIMIT = int(os.getenv("MEDICOVER_RATE_LIMIT", "60"))       # requests per window
RATE_LIMIT_WINDOW = int(os.getenv("MEDICOVER_LIMIT_WINDOW", "60"))    # window size in seconds

# 3. Request Boundary & Timeout Settings
MAX_CONTENT_LENGTH = int(os.getenv("MEDICOVER_MAX_CONTENT", str(1 * 1024 * 1024))) # 1MB request size cap (Condition 7)
REQUEST_TIMEOUT = float(os.getenv("MEDICOVER_TIMEOUT", "3.0"))  # 3 seconds execution processing cap (Condition 9)

# 4. Feature Flags (Condition 2)
# Activates the epidemiologically calibrated ClinicalCalibrationEngine if True.
# Fallback to the original app.py CSV-based engine if False.
FEATURE_FLAGS = {
    "USE_HYBRID_CALIBRATION_ENGINE": os.getenv("MEDICOVER_USE_HYBRID", "True").lower() in ("true", "1"),
    "ENABLE_OLLAMA_UPSTREAM": os.getenv("MEDICOVER_ENABLE_LLM", "False").lower() in ("true", "1"),
    "ENABLE_PHYSICIAN_REVIEW": os.getenv("MEDICOVER_ENABLE_PHYSICIAN_REVIEW", "True").lower() in ("true", "1")
}

# 5. Clinical Calibration & Realism Thresholds (Condition 10)
# All clinical scores, penalties, and ceilings are centralized here
CALIBRATION_THRESHOLDS = {
    # Ceilings
    "CONFIDENCE_CEILING": 90.0,       # Condition 6 & strict 90% cap rule
    "SINGLE_SYMPTOM_CAP": 65.0,        # Single-symptom high confidence cap

    # Scoring Weights
    "PRIMARY_SYMPTOM_WEIGHT": 10.0,
    "SECONDARY_SYMPTOM_WEIGHT": 4.0,
    "RED_FLAG_WEIGHT": 15.0,

    # Penalties
    "RARITY_PENALTY": -3.0,
    "FALSE_POSITIVE_PENALTY": -15.0,  # Condition 2 False-Positive suppression
    "CHRONICITY_MISMATCH_PENALTY": -12.0,  # Condition 3 standard mismatch
    "CHRONICITY_MISMATCH_EXCEPT_PENALTY": -5.0,  # Condition 3 mismatch with red flags

    # Boosts & Ratios
    "EMERGENCY_BOOST": 12.0,
    "EMERGENCY_BLENDED_BOOST": 8.0,
    "CLINICAL_BLEND_RATIO": 0.65,
    "ML_BLEND_RATIO": 0.35,

    # Clinical Confidence Bands Raw Score Thresholds
    "RARE_HIGH_THRESHOLD": 28.0,
    "COMMON_HIGH_THRESHOLD": 24.0,
    "MODERATE_THRESHOLD": 10.0,
    "MODERATE_FALLBACK_THRESHOLD": 8.0
}

# 6. Structured Observability Logging Settings (Condition 3 & 11)
LOG_LEVEL = os.getenv("MEDICOVER_LOG_LEVEL", "INFO")
LOG_FILE_PATH = os.getenv("MEDICOVER_LOG_FILE", "error.log")
ENABLE_CONSOLE_LOGS = True

# 7. Patient Record Logging — Google Sheets Integration (Phase 1)
# Set MEDICOVER_PATIENT_LOGGING_ENABLED=True to activate.
# All other values default to empty/safe — app starts normally without them.
PATIENT_LOGGING = {
    # Master switch — False = logging silently skipped, predictions unaffected
    "ENABLED": os.getenv("MEDICOVER_PATIENT_LOGGING_ENABLED", "False").lower() in ("true", "1"),

    # Absolute path to the Google Service Account credentials JSON file
    # e.g. C:\credentials\medicover-sheets-sa.json
    "GOOGLE_CREDENTIALS_PATH": os.getenv("MEDICOVER_GOOGLE_CREDENTIALS_PATH", ""),

    # The ID portion of the Google Sheet URL:
    # https://docs.google.com/spreadsheets/d/<SPREADSHEET_ID>/edit
    "SPREADSHEET_ID": os.getenv("MEDICOVER_SPREADSHEET_ID", ""),

    # Name of the patient records worksheet (auto-created if missing)
    "WORKSHEET_NAME": os.getenv("MEDICOVER_WORKSHEET_NAME", "Patient Records"),

    # Seconds within which identical submissions are treated as duplicates
    # (protects against double-clicks and browser retries)
    "DEDUP_WINDOW_SECONDS": int(os.getenv("MEDICOVER_DEDUP_WINDOW", "30")),
}

# 8. AI Specialist Fallback — Provider-Abstracted Configuration (Phase 2)
# Activated by setting MEDICOVER_AI_FALLBACK_ENABLED=True.
# All values default to safe/off — app works normally without any of these.
AI_FALLBACK = {
    # Master switch
    "ENABLED": os.getenv("MEDICOVER_AI_FALLBACK_ENABLED", "False").lower() in ("true", "1"),

    # Active provider: "openrouter" (default) | "gemini" | "openai"
    "PROVIDER": os.getenv("MEDICOVER_AI_PROVIDER", "openrouter"),

    # ── OpenRouter (Primary Provider) ──────────────────────────────────────────
    # Free models: qwen/qwen-2.5-72b-instruct:free
    #              deepseek/deepseek-r1-0528:free
    #              mistralai/mistral-small:free
    "OPENROUTER_API_KEY": os.getenv("OPENROUTER_API_KEY", ""),
    "OPENROUTER_MODEL":   os.getenv("OPENROUTER_MODEL",   "qwen/qwen-2.5-72b-instruct:free"),

    # ── Gemini (Future Optional) ────────────────────────────────────────────────
    "GEMINI_API_KEY": os.getenv("GEMINI_API_KEY", ""),
    "GEMINI_MODEL":   os.getenv("MEDICOVER_GEMINI_MODEL", "gemini-1.5-flash"),

    # ── OpenAI (Future Optional) ────────────────────────────────────────────────
    "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY", ""),
    "OPENAI_MODEL":   os.getenv("OPENAI_MODEL",   "gpt-4o-mini"),

    # Request timeout in seconds — keeps response time acceptable
    "TIMEOUT_SECONDS": float(os.getenv("MEDICOVER_AI_FALLBACK_TIMEOUT", "8.0")),
}
