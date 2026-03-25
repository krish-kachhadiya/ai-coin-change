# ============================================================
#  AI-Coin Change — History Storage
#  history_store.py — JSON-based persistent history
# ============================================================

import json
import os
from datetime import datetime, timezone
from typing import Dict, List

HISTORY_FILE = "history.json"

def _load() -> List[Dict]:
    """Load history from JSON file safely."""
    if not os.path.exists(HISTORY_FILE):
        return []
    try:
        with open(HISTORY_FILE, "r") as f:
            content = f.read()
            if not content:
                return []
            return json.loads(content)
    except (json.JSONDecodeError, IOError):
        return []

def _save(data: List[Dict]) -> None:
    """Save history to JSON file with clean formatting."""
    try:
        with open(HISTORY_FILE, "w") as f:
            json.dump(data, f, indent=2)
    except IOError as e:
        print(f"Error saving history: {e}")

def save_record(
    amount: float,
    currency: str,
    mode: str,
    solutions: List[Dict],
    best: Dict
) -> Dict:
    """
    Saves a new calculation. 
    Limits history to 200 records to keep the app fast.
    """
    record = {
        "id"        : _next_id(),
        "amount"    : amount,
        "currency"  : currency,
        "mode"      : mode,
        "solutions" : _serialize(solutions),
        "best"      : _serialize_one(best),
        # Using a clean ISO format for the frontend to parse
        "timestamp" : datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    
    history = _load()
    history.insert(0, record)   # Add new record to the top (newest first)
    
    # Keep only the last 200 records to prevent file bloat
    if len(history) > 200:
        history = history[:200]
        
    _save(history)
    return record

def get_history() -> List[Dict]:
    """Returns all past records, newest first."""
    return _load()

def _next_id() -> int:
    """Generates the next unique ID for the history record."""
    history = _load()
    return (history[0]["id"] + 1) if history else 1

def _serialize(solutions: List[Dict]) -> List[Dict]:
    """Converts list of solutions into JSON-safe format."""
    return [_serialize_one(s) for s in solutions]

def _serialize_one(sol: Dict) -> Dict:
    """
    Converts float coin keys (like 0.5 or 20.0) into strings.
    This is required because JSON keys must be strings.
    """
    combo_str = {str(k): v for k, v in sol["combination"].items()}
    return {
        "combination"   : combo_str,
        "variety"       : sol["variety"],
        "total_coins"   : sol["total_coins"],
        "max_repetition": sol["max_repetition"],
        "score"         : sol["score"],
    }