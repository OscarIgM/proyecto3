from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv

# Cargar .env
load_dotenv()

_mongo = None

def get_mongo():
    global _mongo
    if _mongo is None:
        uri = os.getenv("MONGO_URI")
        db_name = os.getenv("DB_NAME", "ufrodb")

        if not uri:
            raise ValueError("❌ MONGO_URI no está definido en .env")

        client = AsyncIOMotorClient(uri)
        _mongo = client[db_name]

    return _mongo
