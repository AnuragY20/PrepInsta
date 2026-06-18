from pathlib import Path
from typing import Any

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.core.config import settings
from app.core.local_database import LocalDatabase

client: AsyncIOMotorClient | None = None
database: AsyncIOMotorDatabase | LocalDatabase | None = None


async def connect_to_mongo() -> None:
    global client, database
    client = AsyncIOMotorClient(settings.MONGODB_URI, serverSelectionTimeoutMS=1500)
    try:
        await client.admin.command("ping")
        database = client[settings.MONGODB_DB]
        await database.users.create_index("email", unique=True)
        await database.resumes.create_index("user_id")
        await database.interviews.create_index([("user_id", 1), ("created_at", -1)])
        await database.contact_messages.create_index([("created_at", -1)])
    except Exception:
        if client:
            client.close()
        client = None
        database = LocalDatabase(Path(__file__).resolve().parents[2] / "local_data" / "prismprep.json")


async def close_mongo_connection() -> None:
    if client:
        client.close()


def get_database() -> AsyncIOMotorDatabase | LocalDatabase:
    if database is None:
        raise RuntimeError("Database is not connected")
    return database
