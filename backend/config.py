# --------------------Single Source of Truth-----------------------
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
MONGODB_DB = os.getenv("MONGODB_DB", "cardiocare")
CLERK_SECRET_KEY = os.getenv("CLERK_SECRET_KEY", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
RESEND_API_KEY = os.getenv("RESEND_API_KEY", "")
RESEND_FROM = os.getenv("RESEND_FROM", "CardioCare <onboarding@resend.dev>")
RAZORPAY_KEY_ID = os.getenv("RAZORPAY_KEY_ID", "")
RAZORPAY_KEY_SECRET = os.getenv("RAZORPAY_KEY_SECRET", "")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")
MODEL_PATH = ROOT / "model" / "heart_model.joblib"

FREE_LIMITS = {"predictions": 1, "chats": 5, "appointments": 0}
PRO_LIMITS = {"predictions": 999999, "chats": 999999, "appointments": 999999}

MONTHLY_AMOUNT_PAISE = 19900
YEARLY_AMOUNT_PAISE = 99900
