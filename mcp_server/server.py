# mcp_server/server.py
import os
import hashlib
from datetime import datetime
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Header, Request
from fastapi.middleware.cors import CORSMiddleware

from orchestrator.pp2_client import call_pp2
from orchestrator.pp1_client import pp1_ask_normativa
from db.mongo import get_mongo
from orchestrator.fuse import fuse_pp2_result

# Configuraciones
API_TOKEN = os.getenv("API_TOKEN", "changeme")
MAX_MB = float(os.getenv("MAX_MB", 5))  # tamaño máximo de imagen
ALLOWED_MIME = ["image/jpeg", "image/png"]

app = FastAPI(title="MCP Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------------- Seguridad -----------------------
async def verify_token(x_api_token: str = Header(...)):
    if x_api_token != API_TOKEN:
        raise HTTPException(401, "Token inválido")

def hash_image(bytes_data: bytes) -> str:
    return hashlib.sha256(bytes_data).hexdigest()

# ----------------------- Health -----------------------
@app.get("/healthz")
async def health():
    return {"ok": True, "status": "healthy", "ts": datetime.utcnow()}

# ----------------------- Tool: identify_person -----------------------
@app.post("/tools/identify_person")
async def identify_person(
    image: UploadFile = File(...),
    x_api_token: str = Header(...)
):
    await verify_token(x_api_token)
    db = get_mongo()

    if image.content_type not in ALLOWED_MIME:
        raise HTTPException(400, f"Tipo MIME no permitido: {image.content_type}")

    img_bytes = await image.read()
    if len(img_bytes) > MAX_MB * 1024 * 1024:
        raise HTTPException(400, f"Archivo excede {MAX_MB} MB")

    img_hash = hash_image(img_bytes)

    # Llamada a PP2
    pp2_raw = await call_pp2(img_bytes)
    fused = fuse_pp2_result(pp2_raw)

    # Logging en Mongo
    await db.tool_logs.insert_one({
        "ts": datetime.utcnow(),
        "tool": "identify_person",
        "filename": image.filename,
        "content_type": image.content_type,
        "hash": img_hash,
        "pp2_raw": pp2_raw,
        "pp2_fused": fused
    })

    return {"pp2": fused, "pp2_raw": pp2_raw, "hash": img_hash}

# ----------------------- Tool: ask_normativa -----------------------
@app.post("/tools/ask_normativa")
async def ask_normativa(
    question: str = Form(...),
    x_api_token: str = Header(...)
):
    await verify_token(x_api_token)
    db = get_mongo()

    if not question.strip():
        raise HTTPException(400, "La pregunta es requerida")

    pp1_raw = await pp1_ask_normativa(question)
    pp1_answer = pp1_raw.get("answer")

    # Logging
    await db.tool_logs.insert_one({
        "ts": datetime.utcnow(),
        "tool": "ask_normativa",
        "question": question,
        "pp1_raw": pp1_raw,
        "pp1_answer": pp1_answer
    })

    return {"pp1_answer": pp1_answer, "pp1_raw": pp1_raw}

# ----------------------- Root -----------------------
@app.get("/")
async def root():
    return {
        "msg": "MCP Server running",
        "tools": ["/tools/identify_person", "/tools/ask_normativa"]
    }
