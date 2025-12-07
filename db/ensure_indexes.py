import asyncio
from db.mongo import get_mongo

async def main():
    db = get_mongo()

    await db.access_logs.create_index([("ts", -1)])
    await db.access_logs.create_index([("user.type", 1), ("ts", -1)])
    await db.access_logs.create_index([("route", 1), ("ts", -1)])
    await db.access_logs.create_index([("decision", 1), ("ts", -1)])

    # --- service_logs índices ---
    await db.service_logs.create_index([("service_name", 1), ("ts", -1)])
    await db.service_logs.create_index([("service_type", 1), ("ts", -1)])
    await db.service_logs.create_index([("status_code", 1), ("ts", -1)])

    print("indices creados correctamente.")

if __name__ == "__main__":
    asyncio.run(main())
