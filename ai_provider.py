"""
ai_provider.py — Phase 2: AI Provider Abstraction Layer
========================================================
Defines a pluggable provider interface so any AI backend can be swapped
through configuration without touching prediction or specialist logic.

Supported providers
-------------------
  openrouter  (default, OpenAI-compatible REST API)
  gemini      (stub — wired up when MEDICOVER_AI_PROVIDER=gemini + GEMINI_API_KEY set)
  openai      (stub — wired up when MEDICOVER_AI_PROVIDER=openai + OPENAI_API_KEY set)

Adding a future provider
------------------------
1. Subclass BaseAIProvider and implement get_specialist_advice().
2. Register it in get_provider() with a new elif branch.
3. No other files need modification.
"""

import re
import json
import logging
import requests
from abc import ABC, abstractmethod

# ── Developer-only logger ──────────────────────────────────────────────────────
try:
    import platform_logging as _plog
    _logger = _plog.logger
except Exception:
    _logger = logging.getLogger("MEDICOVER_AI_PROVIDER")
    if not _logger.handlers:
        _h = logging.StreamHandler()
        _h.setFormatter(logging.Formatter("[%(levelname)s] (%(name)s) %(message)s"))
        _logger.addHandler(_h)
        _logger.setLevel(logging.INFO)

# ── Allowed specialist values (validated on every AI response) ─────────────────
VALID_SPECIALISTS = {
    "Cardiologist",
    "Neurologist",
    "Dermatologist",
    "Gastroenterologist",
    "Orthopedic Specialist",
    "Pulmonologist",
    "ENT Specialist",
    "Endocrinologist",
    "Urologist",
    "Psychiatrist",
    "Gynecologist",
    "Rheumatologist",
    "Ophthalmologist",
    "Allergist / Immunologist",
    "General Physician",
}

# ── Compact prompt template (minimises token cost) ─────────────────────────────
_SYSTEM_PROMPT = (
    "You are a concise medical triage assistant. "
    "Return ONLY a valid JSON object — no markdown, no prose, no code fences."
)

_USER_PROMPT_TEMPLATE = """\
Patient details:
- Symptoms: {symptoms}
- Predicted condition: {disease}
- Severity: {severity} | Duration: {duration} | Age: {age} | Gender: {gender}

Return exactly this JSON structure (no extra keys):
{{
  "specialist": "<one value from the allowed list>",
  "health_tips": ["tip1","tip2","tip3","tip4","tip5"],
  "warning_signs": ["sign1","sign2","sign3","sign4"],
  "prevention_tips": ["tip1","tip2","tip3","tip4"]
}}

Allowed specialist values: {specialists}

Rules:
- health_tips: exactly 4-5 short actionable items
- warning_signs: 3-5 items beginning with "Seek care if..."
- prevention_tips: 3-5 short lifestyle suggestions
- No medical jargon, no lengthy explanations
"""


# ═══════════════════════════════════════════════════════════════════════════════
# Base Provider Contract
# ═══════════════════════════════════════════════════════════════════════════════

class BaseAIProvider(ABC):
    """
    Abstract base for all AI providers.
    Subclasses implement get_specialist_advice() and return a structured dict
    or None on any failure. They must NEVER raise.
    """

    @abstractmethod
    def get_specialist_advice(self, context: dict) -> dict | None:
        """
        Parameters
        ----------
        context : dict
            Keys: symptoms, disease, severity, duration, age, gender

        Returns
        -------
        dict | None
            On success: {"specialist": str, "health_tips": list,
                         "warning_signs": list, "prevention_tips": list}
            On failure: None
        """

    # ── Shared helpers (available to all subclasses) ───────────────────────────

    def _build_prompt(self, context: dict) -> str:
        return _USER_PROMPT_TEMPLATE.format(
            symptoms    = context.get("symptoms",  "Not specified"),
            disease     = context.get("disease",   "Not determined"),
            severity    = context.get("severity",  "Not specified"),
            duration    = context.get("duration",  "Not specified"),
            age         = context.get("age",       "Not specified"),
            gender      = context.get("gender",    "Not specified"),
            specialists = ", ".join(sorted(VALID_SPECIALISTS)),
        )

    def _parse_response(self, raw_text: str) -> dict | None:
        """
        Robustly parse AI text output into a validated specialist dict.
        Handles three common formats:
          1. Plain JSON object
          2. JSON wrapped in ```json ... ``` markdown fences
          3. JSON embedded anywhere in surrounding prose
        """
        if not raw_text:
            return None

        text = raw_text.strip()

        # Strategy 1: direct parse
        parsed = self._try_json_parse(text)
        if parsed:
            return self._validate(parsed)

        # Strategy 2: strip markdown fences
        fenced = re.sub(r"```(?:json)?\s*", "", text, flags=re.IGNORECASE).strip(" `")
        parsed = self._try_json_parse(fenced)
        if parsed:
            return self._validate(parsed)

        # Strategy 3: extract first {...} block
        m = re.search(r"\{[\s\S]*\}", text)
        if m:
            parsed = self._try_json_parse(m.group(0))
            if parsed:
                return self._validate(parsed)

        _logger.warning("[AIProvider] Could not parse JSON from AI response.")
        return None

    @staticmethod
    def _try_json_parse(text: str) -> dict | None:
        try:
            obj = json.loads(text)
            return obj if isinstance(obj, dict) else None
        except (json.JSONDecodeError, ValueError):
            return None

    @staticmethod
    def _validate(parsed: dict) -> dict | None:
        """
        Validate that required keys are present and specialist is from the allowed list.
        Normalises list values to plain Python lists of strings.
        """
        required = {"specialist", "health_tips", "warning_signs", "prevention_tips"}
        if not required.issubset(parsed.keys()):
            _logger.warning(
                f"[AIProvider] Missing required keys in AI response. "
                f"Got: {set(parsed.keys())}"
            )
            return None

        specialist = str(parsed["specialist"]).strip()
        if specialist not in VALID_SPECIALISTS:
            # Fuzzy correction: find closest allowed value
            lower = specialist.lower()
            match = next(
                (v for v in VALID_SPECIALISTS if v.lower() in lower or lower in v.lower()),
                None
            )
            if match:
                _logger.info(
                    f"[AIProvider] Specialist '{specialist}' corrected to '{match}'."
                )
                specialist = match
            else:
                _logger.warning(
                    f"[AIProvider] Unknown specialist '{specialist}'. Defaulting to General Physician."
                )
                specialist = "General Physician"

        def _to_list(val) -> list:
            if isinstance(val, list):
                return [str(x).strip() for x in val if str(x).strip()]
            return [str(val).strip()] if val else []

        return {
            "specialist":       specialist,
            "health_tips":      _to_list(parsed["health_tips"])[:5],
            "warning_signs":    _to_list(parsed["warning_signs"])[:5],
            "prevention_tips":  _to_list(parsed["prevention_tips"])[:5],
        }


# ═══════════════════════════════════════════════════════════════════════════════
# OpenRouter Provider (Primary)
# ═══════════════════════════════════════════════════════════════════════════════

class OpenRouterProvider(BaseAIProvider):
    """
    OpenRouter AI provider — uses the OpenAI-compatible REST API.
    Recommended free models: qwen/qwen-2.5-72b-instruct:free,
                             deepseek/deepseek-r1-0528:free,
                             mistralai/mistral-small:free
    """

    _API_URL = "https://openrouter.ai/api/v1/chat/completions"

    def __init__(self, api_key: str, model: str, timeout: float):
        self._api_key = api_key
        self._model   = model
        self._timeout = timeout

    def get_specialist_advice(self, context: dict) -> dict | None:
        try:
            prompt = self._build_prompt(context)

            payload = {
                "model": self._model,
                "messages": [
                    {"role": "system", "content": _SYSTEM_PROMPT},
                    {"role": "user",   "content": prompt},
                ],
                "max_tokens":  400,
                "temperature": 0.3,  # Low temp for consistent, structured output
            }

            headers = {
                "Authorization":  f"Bearer {self._api_key}",
                "Content-Type":   "application/json",
                "HTTP-Referer":   "https://medicover.app",
                "X-Title":        "Medicover AI Healthcare",
            }

            response = requests.post(
                self._API_URL,
                json=payload,
                headers=headers,
                timeout=self._timeout,
            )
            response.raise_for_status()

            resp_json  = response.json()
            raw_text   = (
                resp_json.get("choices", [{}])[0]
                         .get("message", {})
                         .get("content", "")
            )

            result = self._parse_response(raw_text)
            if result:
                _logger.info(
                    f"[OpenRouterProvider] ✓ Specialist advice generated. "
                    f"Model: {self._model} | Specialist: {result['specialist']}"
                )
            return result

        except requests.exceptions.Timeout:
            _logger.warning(
                f"[OpenRouterProvider] Request timed out after {self._timeout}s. "
                "Falling back to General Physician."
            )
            return None
        except requests.exceptions.HTTPError as exc:
            _logger.error(f"[OpenRouterProvider] HTTP error: {exc}")
            return None
        except requests.exceptions.ConnectionError:
            _logger.warning("[OpenRouterProvider] Connection error. API unreachable.")
            return None
        except Exception as exc:
            _logger.error(f"[OpenRouterProvider] Unexpected error: {exc}")
            return None


# ═══════════════════════════════════════════════════════════════════════════════
# Gemini Provider (Future — stub)
# ═══════════════════════════════════════════════════════════════════════════════

class GeminiProvider(BaseAIProvider):
    """
    Google Gemini provider stub.
    To activate: set MEDICOVER_AI_PROVIDER=gemini and GEMINI_API_KEY.
    Implement get_specialist_advice() using the Gemini REST API when needed.
    """

    _API_URL_TEMPLATE = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        "{model}:generateContent?key={api_key}"
    )

    def __init__(self, api_key: str, model: str, timeout: float):
        self._api_key = api_key
        self._model   = model
        self._timeout = timeout

    def get_specialist_advice(self, context: dict) -> dict | None:
        try:
            prompt = self._build_prompt(context)
            url    = self._API_URL_TEMPLATE.format(
                model=self._model, api_key=self._api_key
            )
            payload = {
                "contents": [{"parts": [{"text": f"{_SYSTEM_PROMPT}\n\n{prompt}"}]}],
                "generationConfig": {
                    "temperature": 0.3,
                    "maxOutputTokens": 400,
                },
            }
            response = requests.post(url, json=payload, timeout=self._timeout)
            response.raise_for_status()
            resp_json = response.json()
            raw_text  = (
                resp_json.get("candidates", [{}])[0]
                         .get("content", {})
                         .get("parts", [{}])[0]
                         .get("text", "")
            )
            result = self._parse_response(raw_text)
            if result:
                _logger.info(
                    f"[GeminiProvider] ✓ Specialist advice generated. "
                    f"Model: {self._model} | Specialist: {result['specialist']}"
                )
            return result
        except Exception as exc:
            _logger.error(f"[GeminiProvider] Error: {exc}")
            return None


# ═══════════════════════════════════════════════════════════════════════════════
# OpenAI Provider (Future — stub)
# ═══════════════════════════════════════════════════════════════════════════════

class OpenAIProvider(BaseAIProvider):
    """
    OpenAI provider stub.
    To activate: set MEDICOVER_AI_PROVIDER=openai and OPENAI_API_KEY.
    Implement get_specialist_advice() using the OpenAI SDK or REST API when needed.
    """

    _API_URL = "https://api.openai.com/v1/chat/completions"

    def __init__(self, api_key: str, model: str, timeout: float):
        self._api_key = api_key
        self._model   = model
        self._timeout = timeout

    def get_specialist_advice(self, context: dict) -> dict | None:
        try:
            prompt  = self._build_prompt(context)
            payload = {
                "model":    self._model,
                "messages": [
                    {"role": "system", "content": _SYSTEM_PROMPT},
                    {"role": "user",   "content": prompt},
                ],
                "max_tokens":  400,
                "temperature": 0.3,
            }
            headers = {
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type":  "application/json",
            }
            response = requests.post(
                self._API_URL, json=payload, headers=headers, timeout=self._timeout
            )
            response.raise_for_status()
            resp_json = response.json()
            raw_text  = (
                resp_json.get("choices", [{}])[0]
                         .get("message", {})
                         .get("content", "")
            )
            result = self._parse_response(raw_text)
            if result:
                _logger.info(
                    f"[OpenAIProvider] ✓ Specialist advice generated. "
                    f"Model: {self._model} | Specialist: {result['specialist']}"
                )
            return result
        except Exception as exc:
            _logger.error(f"[OpenAIProvider] Error: {exc}")
            return None


# ═══════════════════════════════════════════════════════════════════════════════
# Provider Factory
# ═══════════════════════════════════════════════════════════════════════════════

def get_provider(config: dict) -> BaseAIProvider | None:
    """
    Return the configured provider instance, or None if the provider
    cannot be initialised (missing key, unknown name, etc.).

    Parameters
    ----------
    config : dict
        The AI_FALLBACK config dict from settings.py.
    """
    provider_name = str(config.get("PROVIDER", "openrouter")).lower().strip()
    timeout       = float(config.get("TIMEOUT_SECONDS", 8.0))

    if provider_name == "openrouter":
        api_key = (config.get("OPENROUTER_API_KEY") or "").strip()
        model   = (config.get("OPENROUTER_MODEL")   or "qwen/qwen-2.5-72b-instruct:free").strip()
        if not api_key:
            _logger.warning(
                "[AIProvider] OPENROUTER_API_KEY not set. AI fallback disabled."
            )
            return None
        _logger.info(
            f"[AIProvider] OpenRouter provider initialised. Model: {model}"
        )
        return OpenRouterProvider(api_key, model, timeout)

    elif provider_name == "gemini":
        api_key = (config.get("GEMINI_API_KEY") or "").strip()
        model   = (config.get("GEMINI_MODEL")   or "gemini-1.5-flash").strip()
        if not api_key:
            _logger.warning(
                "[AIProvider] GEMINI_API_KEY not set. AI fallback disabled."
            )
            return None
        _logger.info(f"[AIProvider] Gemini provider initialised. Model: {model}")
        return GeminiProvider(api_key, model, timeout)

    elif provider_name == "openai":
        api_key = (config.get("OPENAI_API_KEY") or "").strip()
        model   = (config.get("OPENAI_MODEL")   or "gpt-4o-mini").strip()
        if not api_key:
            _logger.warning(
                "[AIProvider] OPENAI_API_KEY not set. AI fallback disabled."
            )
            return None
        _logger.info(f"[AIProvider] OpenAI provider initialised. Model: {model}")
        return OpenAIProvider(api_key, model, timeout)

    else:
        _logger.warning(
            f"[AIProvider] Unknown provider '{provider_name}'. "
            "Supported: openrouter, gemini, openai."
        )
        return None
