# main.py
import os
from datetime import datetime
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from orchestrator.pp2_client import call_pp2
from orchestrator.pp1_client import pp1_ask_normativa
from orchestrator.fuse import fuse_pp2_result
from db.mongo import get_mongo
from metrics_router import router as metrics_router

app = FastAPI(title="PP3 Orchestrator")
app.include_router(metrics_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/healthz")
async def health():
    return {"ok": True, "status": "healthy", "ts": datetime.utcnow()}


@app.post("/identify-and-answer")
async def identify_and_answer(
    image: UploadFile = File(...),
    question: str = Form(...)
):
    db = get_mongo()

    print("\n=== Nueva petición /identify-and-answer ===")
    print("Filename:", image.filename)
    print("Content-Type:", image.content_type)
    print("Question:", question)

    if not image.content_type.startswith("image/"):
        raise HTTPException(400, "El archivo debe ser una imagen válida")

    # ---------- PP2 siempre corre ----------
    img_bytes = await image.read()
    print("Tamaño imagen recibida:", len(img_bytes), "bytes")

    print("Llamando PP2...")
    pp2_raw = await call_pp2(img_bytes)
    print("Respuesta PP2:", pp2_raw)

    fused = fuse_pp2_result(pp2_raw)
    print("Fusión:", fused)

    # ---------- PP1 SIEMPRE corre ----------
    print("Llamando PP1...")
    pp1_raw = await pp1_ask_normativa(question)
    print("Respuesta PP1:", pp1_raw)

    pp1_answer = pp1_raw.get("answer")

    # ---------- LOG ----------
    await db.access_logs.insert_one({
        "ts": datetime.utcnow(),
        "route": "/identify-and-answer",
        "filename": image.filename,
        "content_type": image.content_type,
        "question": question,
        "pp2_raw": pp2_raw,
        "pp2_fused": fused,
        "pp1_raw": pp1_raw,
        "pp1_answer": pp1_answer
    })

    print("Log guardado en MongoDB.")
    print("=== FIN petición ===\n")

    # ---------- RESPONSE FINAL ----------
    return {
        "pp2": fused,
        "pp1_answer": pp1_answer
    }
