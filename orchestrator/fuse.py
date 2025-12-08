import os
from typing import Dict, Any

THRESHOLD = float(os.getenv("THRESHOLD", "0.75"))
MARGIN = float(os.getenv("MARGIN", "0.15"))

def fuse_pp2_result(pp2: Dict[str, Any]) -> Dict[str, Any]:
 

    if not pp2 or not isinstance(pp2, dict):
        return {"decision": "unknown", "score": None}

    score = pp2.get("score")
    is_me = pp2.get("is_me")

    if is_me is True:
        return {"decision": "identified", "score": score}

    if is_me is False:
        # igual devolvemos score
        return {"decision": "non identtified", "score": score}

    if score is None:
        return {"decision": "unknown", "score": None}

    # Identifid
    if score >= THRESHOLD:
        return {"decision": "identified", "score": score}

    if THRESHOLD - MARGIN <= score < THRESHOLD:
        return {"decision": "ambiguous", "score": score}

    # Unknown
    return {"decision": "unknown", "score": score}
