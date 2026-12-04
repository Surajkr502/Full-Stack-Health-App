from pymongo import MongoClient, ASCENDING

from .config import MONGODB_DB, MONGODB_URI

client = MongoClient(MONGODB_URI)
db = client[MONGODB_DB]

def ensure_indexes() -> None:
    db.appointments.create_index(
        [("doctor_id", ASCENDING), ("date", ASCENDING), ("slot", ASCENDING)]
    )
    db.subscriptions.create_index("user_id", unique=True)
    db.predictions.create_index([("user_id", ASCENDING), ("created_at", ASCENDING)])
    db.chats.create_index([("user_id", ASCENDING), ("timestamp", ASCENDING)])
    db.doctors.create_index("speciality")
    db.payments.create_index("user_id")