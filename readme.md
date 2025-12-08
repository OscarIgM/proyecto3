# PP3 -- Agente Orquestador MCP con Analítica en MongoDB

## 1. Descripción General

Este proyecto implementa un agente orquestador capaz de integrar dos
microservicios inteligentes:

-   **PP2 (Verificador Facial -- Flask)**: analiza una imagen, detecta
    rostros y calcula un score de similitud.
-   **PP1 (Asistente Normativo -- FastAPI)**: recibe una consulta en
    texto y entrega una respuesta basada en embeddings y búsqueda
    semántica.
-   **PP3 (Orquestador -- FastAPI)**: coordina ambos servicios, fusiona
    resultados, registra métricas y devuelve una respuesta unificada.

La arquitectura contempla registro centralizado en **MongoDB**, métricas
agregadas y manejo seguro de archivos.

------------------------------------------------------------------------

## 2. Arquitectura

-   **PP2 (Flask)**
    -   Procesamiento de imágenes\
    -   Embeddings faciales (MTCNN + InceptionResnetV1)\
    -   Clasificación con modelo sklearn\
    -   Expone endpoint `/verify`
-   **PP1 (FastAPI)**
    -   Procesamiento y embeddings de texto\
    -   Búsqueda semántica FAISS\
    -   Expone endpoint `/ask`
-   **PP3 Orquestador (FastAPI)**
    -   Endpoint principal `/identify-and-answer`
    -   Envía imagen → PP2\
    -   Envía texto → PP1\
    -   Fusiona resultados con `fuse_pp2_result`\
    -   Registra logs en MongoDB\
    -   Expone métricas REST:
        -   `/metrics/summary`\
        -   `/metrics/decisions`\
        -   `/metrics/services`\
        -   `/metrics/by-user-type`

------------------------------------------------------------------------

## 3. Endpoints Principales

### **POST /identify-and-answer**

Envía imagen + pregunta\
Retorna:\
- Resultado PP2 (decision + score)\
- Respuesta normativa PP1\
- Métricas del proceso

### **GET /healthz**

Healthcheck del orquestador.

### **Métricas (GET)**

-   `/metrics/summary`
-   `/metrics/decisions`
-   `/metrics/services`
-   `/metrics/by-user-type`

------------------------------------------------------------------------

## 4. Requisitos

### **Tecnologías Utilizadas**

-   Python 3.12\
-   FastAPI\
-   Flask\
-   MongoDB (Atlas o Docker local)\
-   facenet-pytorch\
-   FAISS\
-   Docker

### **Instalación**

    pip install -r requirements.txt

------------------------------------------------------------------------

## 5. Ejecución con Docker

### **Build**

    docker build -t pp3-orchestrator .

### **Run**

    docker run -p 8000:8000 --env-file .env pp3-orchestrator

------------------------------------------------------------------------

## 6. Variables de Entorno (.env)

Cada microservicio posee su propio archivo `.env`.\
Ejemplo para PP3:

    PP1_URL=http://localhost:8001/ask
    PP2_URL=http://localhost:8002/verify
    MONGO_URI=mongodb://localhost:27017
    THRESHOLD=0.75
    MARGIN=0.15

------------------------------------------------------------------------

## 7. Pruebas

Incluye: - pytest con mocks de PP1/PP2\
- pruebas manuales con curl/Postman\
- verificación de métricas en MongoDB

------------------------------------------------------------------------

## 8. Despliegue

Incluye: - Dockerfile por microservicio\
- Healthcheck\
- Uso opcional de Gunicorn (solo para FastAPI)\
- Variables gestionadas mediante `.env`

------------------------------------------------------------------------

## 9. Conclusión

PP3 consolida un sistema modular, escalable y trazable basado en
microservicios, integrando visión por computador, NLP y monitoreo
centralizado.
