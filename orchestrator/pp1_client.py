# orchestrator/pp1_client.py

import httpx
import os
import re
from datetime import datetime
from typing import Dict, Any
from db.mongo import get_mongo

# URL del PP1 (tu app Flask)
PP1_URL = os.getenv("PP1_URL")
TIMEOUT = float(os.getenv("TIMEOUT", "8.0"))

client = httpx.AsyncClient(timeout=TIMEOUT)


def normalize_text(text: str) -> str:
    """ Normaliza la respuesta del PP1 para evitar basura o saltos innecesarios. """

    if not text:
        return ""

    text = re.sub(r"\s+", " ", text)
    return text.strip()


async def pp1_ask_normativa(question: str) -> Dict[str, Any]:
    """
    Envía la consulta a tu PP1 (Flask RAG).
    
    Tu Flask espera:
        { "query": "texto", "provider": "chatgpt" }

    Retorna:
        { "ok": bool, "answer": str | None }
    """

    db = get_mongo()

    log = {
        "service_name": "pp1",
        "service_type": "normativa",
        "ts": datetime.utcnow(),
        "request": {"query": question, "provider": "chatgpt"}
    }

    payload = {
        "query": question,
        "provider": "chatgpt"  # puedes parametrizarlo después
    }

    try:
        r = await client.post(PP1_URL, json=payload)
        r.raise_for_status()

        data = r.json()
        answer = normalize_text(data.get("answer", ""))

        log["status_code"] = r.status_code
        log["response"] = {"answer": answer}
        await db.service_logs.insert_one(log)

        return {
            "ok": True,
            "answer": answer
        }

    except Exception as e:
        log["status_code"] = 500
        log["error"] = str(e)
        await db.service_logs.insert_one(log)

        return {
            "ok": False,
            "answer": None
        }
