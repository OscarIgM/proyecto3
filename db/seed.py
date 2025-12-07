import asyncio
from datetime import datetime, timedelta
from db.mongo import get_mongo

async def main():
    db = get_mongo()

    # Datos de ejemplo para access_logs
    access_examples = [
        {
            "ts": datetime.utcnow(),
            "route": "/auth/login",
            "user": {"id": "1", "type": "admin"},
            "decision": "allow",
        },
        {
            "ts": datetime.utcnow() - timedelta(minutes=5),
            "route": "/api/data",
            "user": {"id": "2", "type": "student"},
            "decision": "deny",
        }
    ]

    # Datos para service_logs
    service_examples = [
        {
            "ts": datetime.utcnow(),
            "service_name": "verificar",
            "service_type": "python",
            "status_code": 200,
        },
        {
            "ts": datetime.utcnow() - timedelta(minutes=10),
            "service_name": "chatbot",
            "service_type": "python",
            "status_code": 500,
        }
    ]

    # Insertar datos
    await db.access_logs.insert_many(access_examples)
    await db.service_logs.insert_many(service_examples)

    print("✔ Datos de ejemplo insertados.")

if __name__ == "__main__":
    asyncio.run(main())
