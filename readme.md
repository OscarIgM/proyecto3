PP3 – Agente Orquestador MCP con Analítica en MongoDB

Este proyecto implementa un agente orquestador capaz de coordinar múltiples microservicios para análisis de imágenes (PP2) y respuestas normativas (PP1). Incluye almacenamiento de métricas, fusión de resultados, endpoints REST, seguridad básica, y despliegue en Docker/EC2.

📌 Componentes del Proyecto

El sistema está compuesto por tres módulos principales:

PP1 – Asistente Normativo (FastAPI)

Procesa consultas basadas en texto.

Usa embeddings semánticos y búsquedas vectoriales (FAISS).

Devuelve respuestas normativas relevantes.

PP2 – Verificador Facial (Flask)

Recibe una imagen y realiza verificación facial mediante:

MTCNN (detección de rostros).

InceptionResnetV1 (embeddings).

Modelo sklearn entrenado para verificación.

Devuelve un score y un indicador is_me.

PP3 – Agente Orquestador (FastAPI)

Recibe imagen + consulta → ejecuta ambos servicios siempre, independiente de resultados.

Aplica reglas de fusión al score de PP2.

Unifica las respuestas de PP1 y PP2.

Registra logs y métricas en MongoDB.

Expone endpoints para análisis y monitoreo.

🚀 Endpoints Principales
1. /identify-and-answer (POST)

Envía imagen + pregunta.
Ejecuta PP2 y PP1, fusiona resultados y devuelve:

{
  "pp2": {
    "decision": "identified | ambiguous | unknown",
    "score": 0.432
  },
  "pp1_answer": "Respuesta normativa generada..."
}

2. Métricas REST

Endpoints para auditoría y análisis:

/metrics/summary

/metrics/by-user-type

/metrics/decisions

/metrics/services

Usan agregaciones MongoDB para estadísticas históricas.

🗂 Estructura del Proyecto
/pp3-orchestrator
│
├── pp1/                 # Asistente normativo (FastAPI)
├── pp2/                 # Verificador facial (Flask)
├── orchestrator/        # Agente principal (FastAPI)
│   ├── fuse.py
│   ├── routes.py
│   ├── services/
│   └── db/
│
├── mcp_server/          # MCP server con tools
│
├── docker/              # Dockerfiles de cada microservicio
│
├── .env.example
├── README.md
└── requirements.txt

🔐 Seguridad Implementada

Validación de MIME type y tamaño máximo de imagen.

Hash de imágenes (para evitar duplicados y auditoría).

Token simple vía header X-API-Key.

Anonimización de IP.

TTL opcional para colecciones temporales.

🧪 Pruebas

Se incluyen:

✔ Pytest (unit tests)

Mocks de PP1 y PP2.

Tests de fusión de decisiones.

Tests de validación de imagen.

✔ Pruebas manuales

Curl/Postman.

Imagen válida / inválida.

Preguntas normativas diversas.

🧰 Variables de Entorno

Cada proyecto tiene su propio .env.
Ejemplo:

MONGO_URI=mongodb://localhost:27017
MONGO_DB=pp3
PP1_URL=http://pp1:8001/ask
PP2_URL=http://pp2:8002/verify
THRESHOLD=0.75
MARGIN=0.15
API_KEY=12345

🐳 Docker

Cada microservicio posee su propio Dockerfile.

Build
docker build -t pp3-orchestrator .

Run
docker run -p 8000:8000 --env-file .env pp3-orchestrator

🌐 Despliegue en EC2 (Resumen)

Instalar Docker + Docker Compose.

Copiar proyecto al servidor.

Crear .env local.

Levantar servicios:

docker compose up -d


Verificar healthcheck:

GET /healthz

📊 MongoDB

Se usa para:

Logs por request.

Métricas por tipo de servicio.

Historial de decisiones.

Auditoría de rendimiento.

Colecciones principales:

logs_pp2

logs_pp1

requests

metrics

🧩 MCP Server

Se implementan dos tools:

identify_person

Consultando directamente PP2.

ask_normativa

Consultando PP1.

Ambos con logging automático en MongoDB.