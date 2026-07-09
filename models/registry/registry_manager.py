import os
import json
import pickle
import logging
from typing import Any, Dict, List, Optional

BASE_DIR = os.path.dirname(__file__)
METADATA_PATH = os.path.join(BASE_DIR, 'metadata.json')


def _load_metadata() -> Dict[str, Any]:
    try:
        with open(METADATA_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logging.error(f"Failed to read model registry metadata at {METADATA_PATH}: {e}")
        return {}



def load_active_model() -> Optional[Any]:
    """Load the actively configured model.
    Returns the unpickled model object or ``None`` if all loading attempts fail.
    """
    meta = _load_metadata()
    active_key = meta.get('active_model')
    if not active_key:
        logging.warning('No active_model defined in metadata; falling back to default.')
        return _load_fallback()

    model_entry = meta.get('models', {}).get(active_key)
    if not model_entry:
        logging.warning(f'Active model "{active_key}" not found in metadata; falling back.')
        return _load_fallback()

    model_file = model_entry.get('file')
    if not model_file:
        logging.warning(f'Model entry for "{active_key}" missing file field; falling back.')
        return _load_fallback()

    model_path = os.path.join(BASE_DIR, model_file)
    try:
        with open(model_path, 'rb') as mf:
            model = pickle.load(mf)
        logging.info(f'Loaded active model "{active_key}" from {model_path}')
        return model
    except Exception as e:
        logging.error(f'Error loading active model {active_key} from {model_path}: {e}')
        return _load_fallback()


def _load_fallback() -> Optional[Any]:
    """Load the legacy fallback model located at project root.
    This ensures the server never crashes on startup.
    """
    fallback_path = os.path.abspath(os.path.join(BASE_DIR, '..', '..', 'ml_random_forest.pkl'))
    try:
        with open(fallback_path, 'rb') as f:
            model = pickle.load(f)
        logging.info(f'Fallback model loaded from {fallback_path}')
        return model
    except Exception as fe:
        logging.critical(f'Fallback model load failed: {fe}')
        return None


def list_available() -> List[str]:
    meta = _load_metadata()
    return list(meta.get('models', {}).keys())


def get_active_version() -> str:
    meta = _load_metadata()
    return meta.get('active_model', '')
