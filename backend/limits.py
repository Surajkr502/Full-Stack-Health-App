from datetime import datetime, timezone

from fastapi import HTTPException

from .config import FREE_LIMITS, PRO_LIMITS
from .db import db


def _now() -> datetime:
    return datetime.now(timezone.utc)


def get_or_create_subscription(user_id: str) -> dict:
    sub = db.subscriptions.find_one({"user_id": user_id})
    if sub:
        if sub.get("plan") == "pro" and sub.get("end_date"):
            end = sub["end_date"]
            if getattr(end, "tzinfo", None) is None:
                end = end.replace(tzinfo=timezone.utc)
            if end < _now():
                db.subscriptions.update_one(
                    {"user_id": user_id},
                    {
                        "$set": {
                            "plan": "free",
                            "status": "expired",
                            "limits": FREE_LIMITS,
                        }
                    },
                )
                sub = db.subscriptions.find_one({"user_id": user_id})
        return sub

    doc = {
        "user_id": user_id,
        "plan": "free",
        "status": "active",
        "razorpay_payment_id": None,
        "razorpay_order_id": None,
        "start_date": _now(),
        "end_date": None,
        "features_used": {"predictions": 0, "chats": 0, "appointments": 0},
        "limits": FREE_LIMITS.copy(),
    }
    db.subscriptions.insert_one(doc)
    return db.subscriptions.find_one({"user_id": user_id})


def serialize_subscription(sub: dict) -> dict:
    end = sub.get("end_date")
    is_expired = False
    if end:
        if getattr(end, "tzinfo", None) is None:
            end = end.replace(tzinfo=timezone.utc)
        is_expired = end < _now()
    return {
        "plan": sub.get("plan", "free"),
        "status": sub.get("status", "active"),
        "is_expired": is_expired,
        "features_used": sub.get("features_used", {}),
        "limits": sub.get("limits", FREE_LIMITS),
        "end_date": end.isoformat() if end else None,
        "start_date": sub.get("start_date").isoformat() if sub.get("start_date") else None,
    }


def check_limit(user_id: str, feature: str) -> dict:
    sub = get_or_create_subscription(user_id)
    plan = sub.get("plan", "free")
    used = int(sub.get("features_used", {}).get(feature, 0))
    limit = int(sub.get("limits", FREE_LIMITS).get(feature, FREE_LIMITS.get(feature, 0)))
    if plan != "pro" and used >= limit:
        raise HTTPException(
            status_code=402,
            detail={
                "message": "Upgrade to Pro",
                "feature": feature,
                "used": used,
                "limit": limit,
                "plan": plan,
            },
        )
    return sub


def increment_usage(user_id: str, feature: str) -> None:
    db.subscriptions.update_one(
        {"user_id": user_id},
        {"$inc": {f"features_used.{feature}": 1}},
        upsert=True,
    )
    get_or_create_subscription(user_id)