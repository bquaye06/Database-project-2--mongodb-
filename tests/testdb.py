from app.db.mongo import get_db

try:
    db = get_db()
    print("Connected OK:", db.name)
except Exception as e:
    print("Connection failed:", repr(e))