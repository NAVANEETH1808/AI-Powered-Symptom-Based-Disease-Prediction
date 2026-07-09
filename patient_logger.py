"""
patient_logger.py — Patient Record Logging
===========================================
Logs one row to Google Sheets after every successful prediction.

Column order (Google Sheets):
  ID | PATIENT NAME | AGE | GENDER | BODY PART | SUB BODY PART | FEELINGS |
  SYMPTOMS | SEVERE | FREQUENCY | DURATION | MEDICAL CONDITIONS |
  PREDICTED 1 | PREDICTED 2 | PREDICTED 3 | SPECIALIST DOCTOR

ID format: YYMM + 4-digit serial
  Examples: 26060001, 26060002, 26060003
  - Serial resets to 0001 each new month (YYMM prefix changes)
  - Serial is derived by reading existing IDs from column A

Activation (environment variables):
  MEDICOVER_PATIENT_LOGGING_ENABLED = True
  MEDICOVER_GOOGLE_CREDENTIALS_PATH = C:\\Projects\\credentials\\service-account.json
  MEDICOVER_SPREADSHEET_ID          = 12RHAdz0zIW_qTYnYaQpaGcEcBog3iLBx4cJh4W9kFQM

Guarantees:
  - log_patient_record() NEVER raises — returns False on any failure.
  - Google Sheets errors print to console and are never exposed to users.
  - Thread-safe: _sheet_lock serialises concurrent write requests.
"""

import os
import threading
from datetime import datetime

# ── Optional Google Sheets packages ───────────────────────────────────────────
_GSPREAD_AVAILABLE = False
try:
    import gspread
    from gspread.exceptions import WorksheetNotFound, SpreadsheetNotFound
    from google.oauth2.service_account import Credentials
    _GSPREAD_AVAILABLE = True
except ImportError:
    pass

# ── Thread-safety primitives ──────────────────────────────────────────────────
_client_lock = threading.Lock()
_sheet_lock  = threading.Lock()

# ── Module-level cache ────────────────────────────────────────────────────────
_client:      object = None
_initialized: bool   = False

# ── Sheet layout ──────────────────────────────────────────────────────────────
RECORD_HEADERS = [
    "ID",
    "PATIENT NAME",
    "AGE",
    "GENDER",
    "BODY PART",
    "SUB BODY PART",
    "FEELINGS",
    "SYMPTOMS",
    "SEVERE",
    "FREQUENCY",
    "DURATION",
    "MEDICAL CONDITIONS",
    "PREDICTED 1",
    "PREDICTED 2",
    "PREDICTED 3",
    "SPECIALIST DOCTOR",
]

_RECORD_WS_NAME = "Patient Records"

_SCOPES = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]


# ═══════════════════════════════════════════════════════════════════════════════
# Config loader
# ═══════════════════════════════════════════════════════════════════════════════

def _get_config() -> dict:
    """Load config from settings.py or fall back to environment variables."""
    try:
        import sys as _sys
        _sys.path.insert(
            0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "config")
        )
        import settings
        return settings.PATIENT_LOGGING
    except Exception:
        pass
    # Direct environment fallback
    return {
        "ENABLED":                os.getenv("MEDICOVER_PATIENT_LOGGING_ENABLED", "False").lower() in ("true", "1"),
        "GOOGLE_CREDENTIALS_PATH": os.getenv("MEDICOVER_GOOGLE_CREDENTIALS_PATH", ""),
        "SPREADSHEET_ID":          os.getenv("MEDICOVER_SPREADSHEET_ID", ""),
        "WORKSHEET_NAME":          os.getenv("MEDICOVER_WORKSHEET_NAME", _RECORD_WS_NAME),
    }


# ═══════════════════════════════════════════════════════════════════════════════
# Google Sheets client — lazy initialisation
# ═══════════════════════════════════════════════════════════════════════════════

def _get_client():
    """
    Lazily initialise and cache the authorised gspread client.
    Thread-safe via double-checked locking.
    Returns None if not configured or initialisation fails.
    """
    global _client, _initialized

    if _initialized:
        return _client

    with _client_lock:
        if _initialized:
            return _client

        _initialized = True

        if not _GSPREAD_AVAILABLE:
            print("[PatientLogger] gspread/google-auth not installed. "
                  "Run: pip install gspread google-auth")
            return None

        cfg = _get_config()

        if not cfg.get("ENABLED"):
            print("[PatientLogger] Patient logging disabled (ENABLED=False). Skipping.")
            return None

        cred_path = (cfg.get("GOOGLE_CREDENTIALS_PATH") or "").strip()
        if not cred_path or not os.path.isfile(cred_path):
            print(f"[PatientLogger] Credentials file not found: '{cred_path}'. "
                  "Set MEDICOVER_GOOGLE_CREDENTIALS_PATH.")
            return None

        spreadsheet_id = (cfg.get("SPREADSHEET_ID") or "").strip()
        if not spreadsheet_id:
            print("[PatientLogger] SPREADSHEET_ID not configured. "
                  "Set MEDICOVER_SPREADSHEET_ID.")
            return None

        try:
            creds   = Credentials.from_service_account_file(cred_path, scopes=_SCOPES)
            _client = gspread.authorize(creds)
            print("[PatientLogger] Google Sheets client initialised successfully.")
        except Exception as exc:
            print(f"[PatientLogger] Client initialisation failed: {exc}")
            _client = None

    return _client


# ═══════════════════════════════════════════════════════════════════════════════
# Worksheet helpers
# ═══════════════════════════════════════════════════════════════════════════════

def _ensure_headers(ws, expected_headers: list) -> None:
    """Write headers if the first row is missing or incorrect."""
    try:
        existing = ws.row_values(1)
        if existing == expected_headers:
            return
        if not existing:
            ws.append_row(expected_headers, value_input_option="RAW")
            print(f"[PatientLogger] Headers written to '{ws.title}'.")
        else:
            ws.update("A1", [expected_headers])
            print(f"[PatientLogger] Headers updated on '{ws.title}'.")
    except Exception as exc:
        print(f"[PatientLogger] Header write error on '{ws.title}': {exc}")


def _get_or_create_worksheet(spreadsheet, name: str, headers: list):
    """Return existing worksheet by name, or create it with the given headers."""
    try:
        ws = spreadsheet.worksheet(name)
    except WorksheetNotFound:
        ws = spreadsheet.add_worksheet(
            title=name,
            rows="5000",
            cols=str(max(len(headers), 16)),
        )
        print(f"[PatientLogger] Worksheet '{name}' created.")
    _ensure_headers(ws, headers)
    return ws


# ═══════════════════════════════════════════════════════════════════════════════
# Patient ID generation
# ═══════════════════════════════════════════════════════════════════════════════

def _generate_patient_id(records_ws) -> str:
    """
    Generate ID: YYMM + 4-digit serial.

    Examples:
        26060001  ← first record in June 2026
        26060002  ← second record in June 2026
        26070001  ← first record in July 2026 (serial resets)

    Algorithm:
        1. Read all values in column A.
        2. Filter to IDs starting with current YYMM and exactly 8 chars long.
        3. Extract the 4-digit serial suffix from each.
        4. Next serial = max(serials) + 1, or 1 if none found.
    """
    now    = datetime.utcnow()
    prefix = now.strftime("%y%m")       # e.g. "2606"

    try:
        all_col_a = records_ws.col_values(1)  # Column A: includes header row

        current_month_ids = [
            val for val in all_col_a[1:]       # skip header row
            if str(val).startswith(prefix) and len(str(val)) == 8
        ]

        if current_month_ids:
            serials = []
            for val in current_month_ids:
                try:
                    serials.append(int(str(val)[4:]))   # last 4 digits
                except ValueError:
                    pass
            next_serial = (max(serials) + 1) if serials else 1
        else:
            next_serial = 1                             # first record this month

    except Exception as exc:
        print(f"[PatientLogger] ID generation error: {exc}")
        next_serial = 1

    return f"{prefix}{next_serial:04d}"


# ═══════════════════════════════════════════════════════════════════════════════
# Public API
# ═══════════════════════════════════════════════════════════════════════════════

def log_patient_record(record: dict) -> bool:
    """
    Append one patient record row to Google Sheets.

    Parameters
    ----------
    record : dict
        Expected keys:
            name, age, gender,
            body_part, sub_body_part, feeling,
            symptoms, severity, frequency, duration,
            medical_history  (list or comma string),
            predictions      (list of up to 3 disease name strings),
            suggested_specialist

    Returns
    -------
    bool
        True  — record saved successfully.
        False — logging skipped or failed (configuration missing, API error, etc.)

    Guarantee
    ---------
    This function NEVER raises. False is the worst possible return value.
    All errors are printed to console only — never shown to users.
    """
    try:
        client = _get_client()
        if client is None:
            return False

        cfg            = _get_config()
        spreadsheet_id = (cfg.get("SPREADSHEET_ID") or "").strip()

        # Serialise sheet writes — prevents race conditions on concurrent requests
        with _sheet_lock:
            try:
                spreadsheet = client.open_by_key(spreadsheet_id)
            except SpreadsheetNotFound:
                print(f"[PatientLogger] Spreadsheet not found: {spreadsheet_id}. "
                      "Share it with the service account email.")
                return False
            except Exception as exc:
                print(f"[PatientLogger] Error opening spreadsheet: {exc}")
                return False

            records_ws = _get_or_create_worksheet(
                spreadsheet, _RECORD_WS_NAME, RECORD_HEADERS
            )

            # ── Generate unique patient ID ─────────────────────────────────
            patient_id = _generate_patient_id(records_ws)

            # ── Extract top 3 predictions ──────────────────────────────────
            predictions = record.get("predictions") or []
            pred1 = str(predictions[0]).strip() if len(predictions) > 0 else ""
            pred2 = str(predictions[1]).strip() if len(predictions) > 1 else ""
            pred3 = str(predictions[2]).strip() if len(predictions) > 2 else ""

            # ── Medical history: list → comma-separated string ─────────────
            med_history = (
                record.get("medical_history")
                or record.get("medicalHistory")
                or []
            )
            if isinstance(med_history, list):
                med_str = ", ".join(str(h).strip() for h in med_history if str(h).strip())
            else:
                med_str = str(med_history).strip()

            # ── Build row (must match RECORD_HEADERS order exactly) ────────
            row = [
                patient_id,
                str(record.get("name",                 "")).strip() or "Unknown",
                str(record.get("age",                  "")).strip(),
                str(record.get("gender",               "")).strip().capitalize(),
                str(record.get("body_part",            "")).strip(),
                str(record.get("sub_body_part",        "")).strip(),
                str(record.get("feeling",              "")).strip(),
                str(record.get("symptoms",             "")).strip(),
                str(record.get("severity",             "")).strip().capitalize(),
                str(record.get("frequency",            "")).strip().capitalize(),
                str(record.get("duration",             "")).strip(),
                med_str,
                pred1,
                pred2,
                pred3,
                str(record.get("suggested_specialist", "")).strip() or "General Physician",
            ]

            records_ws.append_row(row, value_input_option="RAW")

        print(
            f"[PatientLogger] Saved | ID: {patient_id} | "
            f"Patient: {str(record.get('name', 'Unknown'))[:25]} | "
            f"Specialist: {record.get('suggested_specialist', 'N/A')} | "
            f"Predicted: {pred1 or 'N/A'}"
        )
        return True

    except Exception as exc:
        print(f"[PatientLogger] Unexpected error: {exc}")
        return False
