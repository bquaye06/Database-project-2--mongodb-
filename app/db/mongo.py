import os
from dotenv import load_dotenv
from pymongo import MongoClient
import certifi

load_dotenv()

_client = None
_db = None

def get_db():
    global _client, _db

    if _db is None:
        uri = os.getenv("MONGO_URI")
        db_name = os.getenv("MONGO_DB", "inventory_db")

        if not uri:
            raise RuntimeError("MONGO_URI is not set")

        _client = MongoClient(
            uri,
            tls=True,
            tlsCAFile=certifi.where(),
            serverSelectionTimeoutMS=10000,
            connectTimeoutMS=10000,
            socketTimeoutMS=20000,
        )

        # Force immediate connection test
        _client.admin.command("ping")
        _db = _client[db_name]

    return _db