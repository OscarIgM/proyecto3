import httpx
import time
from typing import Dict, Any
from db.mongo import get_mongo
import os

PP2_URL = os.getenv("PP2_URL", "http://localhost:8002/verify")
TIMEOUT = float(os.getenv("TIMEOUT", "10"))
RETRIES = 2


async def log_service(event: Dict[str, Any]):
    db = get_mongo()
    await db.service_logs.insert_one(event)


async def call_pp2(image_bytes: bytes) -> Dict[str, Any]:
    """
    Envía imagen a PP2 usando multipart/form-data,
    tal como el servicio PP2 (Flask) lo espera.
    """
    attempt = 0

    while attempt <= RETRIES:
        start = time.time()

        try:
            # Multipart form-data correcto
            files = {
                "image": ("image.jpg", image_bytes, "image/jpeg")
            }

            async with httpx.AsyncClient(timeout=TIMEOUT) as client:
                resp = await client.post(PP2_URL, files=files)
                duration = round(time.time() - start, 3)

                # Log del servicio
                await log_service({
                    "service_name": "PP2",
                    "service_type": "face-verification",
                    "status_code": resp.status_code,
                    "duration": duration,
                    "ts": time.time(),
                    "payload_size": len(image_bytes),
                })

                resp.raise_for_status()
                return resp.json()

        except httpx.TimeoutException:
            attempt += 1
            if attempt > RETRIES:
                await log_service({
                    "service_name": "PP2",
                    "service_type": "face-verification",
                    "status_code": 408,
                    "error": "timeout",
                    "ts": time.time(),
                })
                return {"error": "timeout", "ok": False}

        except httpx.RequestError as e:
            attempt += 1
            if attempt > RETRIES:
                await log_service({
                    "service_name": "PP2",
                    "service_type": "face-verification",
                    "status_code": 503,
                    "error": str(e),
                    "ts": time.time(),
                })
                return {"error": "connection_error", "ok": False}

        except Exception as e:
            await log_service({
                "service_name": "PP2",
                "service_type": "face-verification",
                "status_code": 500,
                "error": str(e),
                "ts": time.time(),
            })
            return {"error": "unknown_error", "ok": False}

    return {"error": "unexpected", "ok": False}
