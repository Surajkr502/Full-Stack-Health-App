from typing import Literal, Optional

from pydantic import BaseModel, Field

class PredictIn(BaseModel):
    user_id: str
    age: int = Field(...,ge=1,le=120,description="Patient's age in years")

    sex: int = Field(...,ge=0,le=1,description="Biological sex encoded as 0 (female) or 1 (male), according to the dataset")

    cp: int = Field(...,ge=0,le=3,description="Chest pain type encoded from 0 to 3 according to the model's training dataset")

    trestbps: float = Field(...,ge=80,le=250,description="Resting blood pressure measured in mmHg")

    chol: float = Field(...,ge=100,le=600,description="Serum cholesterol level measured in mg/dL")

    fbs: int = Field(...,ge=0,le=1,description="Fasting blood sugar indicator encoded as 1 if greater than 120 mg/dL, otherwise 0")

    restecg: int = Field(...,ge=0,le=2,description="Resting electrocardiogram (ECG) result encoded from 0 to 2 according to the dataset")

    thalach: int = Field(...,ge=60,le=220,description="Maximum heart rate achieved during the exercise test, measured in beats per minute")

    exang: int = Field(...,ge=0,le=1,description="Exercise-induced angina indicator encoded as 1 for yes and 0 for no")

    oldpeak: float = Field(...,ge=-5,le=10,description="ST-segment depression (oldpeak) measured during exercise relative to rest")

    slope: int = Field(...,ge=0,le=2,description="Slope category of the peak exercise ST segment, encoded from 0 to 2 according to the dataset")

    ca: int = Field(...,ge=0,le=3,description="Number of major coronary vessels (0 to 3) visualized using fluoroscopy")

    thal: int = Field(...,ge=1,le=3,description="Thalassemia-related test category encoded from 1 to 3 according to the dataset")


class ChatIn(BaseModel):
    user_id: str
    message: str
    prediction_context: str = "No prediction yet"
    stream: bool = False


class BookIn(BaseModel):
    user_id: str
    doctor_id: str
    patient_name: str
    patient_age: int = Field(..., ge=1, le=120, description="")
    mobile: str
    symptoms: str = ""
    date: str
    slot: str
    attach_prediction: bool = False
    patient_email: str = ""


class CancelIn(BaseModel):
    user_id: str


class RescheduleIn(BaseModel):
    user_id: str
    date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    slot: str = Field(..., pattern=r"^\d{2}:\d{2}$")


class CreateOrderIn(BaseModel):
    user_id: str
    plan: Literal["monthly", "yearly"]


class VerifyPaymentIn(BaseModel):
    user_id: str
    razorpay_payment_id: str
    razorpay_order_id: str
    razorpay_signature: str
    billing: Literal["monthly", "yearly"] = "monthly"


class SavePredictionIn(BaseModel):
    user_id: str
    prediction_id: Optional[str] = None
