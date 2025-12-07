# orchestrator/fuse.py
import os
from typing import Dict, Any

THRESHOLD = float(os.getenv("THRESHOLD", "0.75"))
MARGIN = float(os.getenv("MARGIN", "0.15"))

def fuse_pp2_result(pp2: Dict[str, Any]) -> Dict[str, Any]:
    """
    PP2 devuelve:
    {
        "is_me": bool,
        "score": float,
        ...
    }
    """

    if not pp2 or not isinstance(pp2, dict):
        return {"decision": "unknown", "score": None}

    score = pp2.get("score")
    is_me = pp2.get("is_me")

    # Si PP2 dice explícitamente si es o no
    if is_me is True:
        return {"decision": "identified", "score": score}

    if is_me is False:
        # igual devolvemos score
        return {"decision": "non identtified", "score": score}

    # Si por alguna razón is_me viene None, usamos score
    if score is None:
        return {"decision": "unknown", "score": None}

    # Identified
    if score >= THRESHOLD:
        return {"decision": "identified", "score": score}

    # Ambiguous
    if THRESHOLD - MARGIN <= score < THRESHOLD:
        return {"decision": "ambiguous", "score": score}

    # Unknown
    return {"decision": "unknown", "score": score}
