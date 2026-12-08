from fastapi import FastAPI
from datetime import datetime, timezone
from typing import Optional

from bson import ObjectId
from fastapi import FastAPI, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from .config import (
    FRONTEND_URL,
    FREE_LIMITS,
    CLERK_SECRET_KEY,
    GROQ_API_KEY,
    MONTHLY_AMOUNT_PAISE,
    RAZORPAY_KEY_ID,      
    RAZORPAY_KEY_SECRET,  
    YEARLY_AMOUNT_PAISE,
)
from .db import db, ensure_indexes
from .emailer import booking_emails
from .limits import activate_pro, check_limit, get_or_create_subscription, increment_usage, serialize_subscription
from .ml import run_prediction
from .schemas import BookIn, CancelIn, ChatIn, CreateOrderIn, PredictIn, RescheduleIn, VerifyPaymentIn



import os

# CLERK_SECRET_KEY = os.getenv("CLERK_SECRET_KEY", "")

def verify_clerk_token(authorization: Optional[str] = None) -> str:
    """
    Verifies the Bearer token received from the Frontend.
    Returns user_id if valid, raises an error if invalid.
    If CLERK_SECRET_KEY is missing and the user is demo-user, allows demo access.
    """

    if not authorization:
        if not CLERK_SECRET_KEY:
            return "demo-user"
        raise HTTPException(401, "Authorization header missing")

    if not authorization.startswith("Bearer "):
        raise HTTPException(401, "Invalid authorization format")
    token = authorization.replace("Bearer ", "", 1).strip()
    if not token:
        raise HTTPException(401, "Token is empty")

    if not CLERK_SECRET_KEY:
        return "demo-user"


    try:
        import jwt as pyjwt
        payload = pyjwt.decode(token, options={"verify_signature": False})
        user_id = payload.get("sub")
        if user_id:
            return str(user_id)
        raise HTTPException(401, "Invalid Clerk token - no user_id")
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(401, f"Invalid Clerk token: {exc}") from exc
def get_user_id(authorization: Optional[str], fallback_user_id: Optional[str] = None) -> str:
    """
    First, try to extract user_id from the token.
    If token is missing and Clerk is not set up, return the fallback user_id.
    """
    if CLERK_SECRET_KEY:
        return verify_clerk_token(authorization)
    if fallback_user_id:
        return fallback_user_id
    return verify_clerk_token(authorization)


from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_indexes()
    yield

app = FastAPI(title="CardioCare Medical Health Support", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL, "http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)





