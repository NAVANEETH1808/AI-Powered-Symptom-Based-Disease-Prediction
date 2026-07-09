"""
ai_fallback.py — Phase 2: AI Specialist Fallback Orchestrator
=============================================================
Thin orchestration layer called by app.py when the prediction engine
resolves to "General Physician" and no specific specialist can be determined.

Design contract
---------------
- get_specialist_advice() NEVER raises — returns None on any failure.
- All AI calls are routed through the provider abstraction (ai_provider.py).
- Provider is lazily initialised and cached for the process lifetime.
- Developer-only logging records every trigger, result, and failure.
- Users never see AI errors; "General Physician" is the silent fallback.

Activation
----------
Set environment variables before starting the Flask app:

  MEDICOVER_AI_FALLBACK_ENABLED = True
  MEDICOVER_AI_PROVIDER         = openrouter        (default)
  OPENROUTER_API_KEY            = <your key>
  OPENROUTER_MODEL              = qwen/qwen-2.5-72b-instruct:free  (default)

Optional overrides:
  MEDICOVER_AI_FALLBACK_TIMEOUT = 8.0               (seconds)

Switching providers later:
  MEDICOVER_AI_PROVIDER = gemini  +  GEMINI_API_KEY = <key>
  MEDICOVER_AI_PROVIDER = openai  +  OPENAI_API_KEY = <key>
"""

import os
import threading
from datetime import datetime

from ai_provider import get_provider, BaseAIProvider

# ── Developer-only logger ──────────────────────────────────────────────────────
try:
    import platform_logging as _plog
    _logger = _plog.logger
except Exception:
    import logging as _logging
    _logger = _logging.getLogger("MEDICOVER_AI_FALLBACK")
    if not _logger.handlers:
        _h = _logging.StreamHandler()
        _h.setFormatter(_logging.Formatter("[%(levelname)s] (%(name)s) %(message)s"))
        _logger.addHandler(_h)
        _logger.setLevel(_logging.INFO)

# ── Provider cache (lazily initialised, one instance per process) ──────────────
_provider_lock:        threading.Lock           = threading.Lock()
_provider:             BaseAIProvider | None    = None
_provider_initialized: bool                     = False


# ═══════════════════════════════════════════════════════════════════════════════
# Config
# ═══════════════════════════════════════════════════════════════════════════════

def _get_config() -> dict:
    """
    Load AI fallback config from settings.py (preferred) or environment directly.
    """
    try:
        import sys as _sys
        _sys.path.insert(
            0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "config")
        )
        import settings
        return settings.AI_FALLBACK
    except Exception:
        pass

    # Direct environment fallback
    return {
        "ENABLED":            os.getenv("MEDICOVER_AI_FALLBACK_ENABLED", "False").lower() in ("true", "1"),
        "PROVIDER":           os.getenv("MEDICOVER_AI_PROVIDER",          "openrouter"),
        "OPENROUTER_API_KEY": os.getenv("OPENROUTER_API_KEY",             ""),
        "OPENROUTER_MODEL":   os.getenv("OPENROUTER_MODEL",               "qwen/qwen-2.5-72b-instruct:free"),
        "TIMEOUT_SECONDS":    float(os.getenv("MEDICOVER_AI_FALLBACK_TIMEOUT", "8.0")),
        "GEMINI_API_KEY":     os.getenv("GEMINI_API_KEY",                 ""),
        "GEMINI_MODEL":       os.getenv("MEDICOVER_GEMINI_MODEL",         "gemini-1.5-flash"),
        "OPENAI_API_KEY":     os.getenv("OPENAI_API_KEY",                 ""),
        "OPENAI_MODEL":       os.getenv("OPENAI_MODEL",                   "gpt-4o-mini"),
    }


# ═══════════════════════════════════════════════════════════════════════════════
# Provider lazy loader
# ═══════════════════════════════════════════════════════════════════════════════

def _get_provider() -> BaseAIProvider | None:
    """
    Lazily initialise and cache the AI provider for the process lifetime.
    Uses double-checked locking for thread safety.
    Returns None if the provider cannot be initialised.
    """
    global _provider, _provider_initialized

    if _provider_initialized:
        return _provider

    with _provider_lock:
        if _provider_initialized:
            return _provider

        _provider_initialized = True   # Mark attempted regardless of outcome
        cfg = _get_config()

        if not cfg.get("ENABLED"):
            _logger.info("[AIFallback] AI specialist fallback disabled via config.")
            return None

        _provider = get_provider(cfg)
        if _provider is None:
            _logger.warning(
                "[AIFallback] Provider could not be initialised. "
                "AI fallback will silently use General Physician."
            )

    return _provider


# ═══════════════════════════════════════════════════════════════════════════════
# Public API
# ═══════════════════════════════════════════════════════════════════════════════

def get_specialist_advice(
    symptoms: str,
    disease:  str,
    severity: str = "",
    duration: str = "",
    age:      str = "",
    gender:   str = "",
) -> dict | None:
    """
    Request AI-generated specialist guidance when the prediction engine
    cannot determine a specific specialist.

    This function is ONLY called when recommendedDoctor == "General Physician".

    Parameters
    ----------
    symptoms  : Comma-separated symptom string from the prediction request.
    disease   : Top predicted disease name (or "Not determined").
    severity  : Patient-reported severity level (mild / moderate / severe).
    duration  : Patient-reported duration string.
    age       : Patient age (string).
    gender    : Patient gender (string).

    Returns
    -------
    dict | None
        On success:
            {
              "specialist":       str,
              "health_tips":      list[str],  # 4–5 items
              "warning_signs":    list[str],  # 3–5 items
              "prevention_tips":  list[str],  # 3–5 items
            }
        On any failure: None
        (caller keeps "General Physician" as the safe default)

    Guarantee
    ---------
    This function NEVER raises. A None return is the worst possible outcome.
    """
    trigger_ts = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")

    try:
        provider = _get_provider()
        if provider is None:
            return None

        context = {
            "symptoms": symptoms or "Not specified",
            "disease":  disease  or "Not determined",
            "severity": severity or "Not specified",
            "duration": duration or "Not specified",
            "age":      str(age)    if age    else "Not specified",
            "gender":   str(gender) if gender else "Not specified",
        }

        _logger.info(
            f"[AIFallback] ▶ Fallback triggered | "
            f"Disease: {context['disease']} | "
            f"Timestamp: {trigger_ts}"
        )

        result = provider.get_specialist_advice(context)

        if result:
            _logger.info(
                f"[AIFallback] ✓ Fallback succeeded | "
                f"Specialist: {result['specialist']} | "
                f"Timestamp: {trigger_ts}"
            )
        else:
            _logger.warning(
                f"[AIFallback] ✗ Fallback returned no result | "
                f"Keeping General Physician | "
                f"Timestamp: {trigger_ts}"
            )

        return result

    except Exception as exc:
        # Last-resort catch — AI fallback must never crash the application
        _logger.error(
            f"[AIFallback] ✗ Unexpected error in fallback orchestration: {exc} | "
            f"Timestamp: {trigger_ts}"
        )
        return None
