# Dockerfile para MCP Server

# --- 1. Imagen base ---
FROM python:3.12-slim

# --- 2. Variables de entorno ---
ENV PYTHONUNBUFFERED=1 \
    VENV_PATH=/opt/venv

# --- 3. Crear directorio de la app ---
WORKDIR /app

# --- 4. Copiar requirements ---
COPY requirements.txt .

# --- 5. Crear virtual environment ---
RUN python -m venv $VENV_PATH \
    && $VENV_PATH/bin/pip install --upgrade pip setuptools wheel \
    && $VENV_PATH/bin/pip install -r requirements.txt

# --- 6. Copiar todo el código ---
COPY . .

# --- 7. Configurar PATH para usar el venv por defecto ---
ENV PATH="$VENV_PATH/bin:$PATH"

# --- 8. Exponer puerto (igual que tu FastAPI) ---
EXPOSE 8000

# --- 9. Comando por defecto (Uvicorn) ---
CMD ["uvicorn", "mcp_server.server:app", "--host", "0.0.0.0", "--port", "8000"]
