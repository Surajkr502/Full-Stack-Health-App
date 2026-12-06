from typing import Tuple

import joblib
import pandas as pd

from .config import MODEL_PATH

SEX_MAP = {0: "F", 1: "M"}
CP_MAP = {0: "TA", 1: "ATA", 2: "NAP", 3: "ASY"}
RESTECG_MAP = {0: "Normal", 1: "ST", 2: "LVH"}
EXANG_MAP = {0: "N", 1: "Y"}
SLOPE_MAP = {0: "Down", 1: "Flat", 2: "Up"}
THAL_MAP = {1: "normal", 2: "fixed defect", 3: "reversible defect"}

_model = None


def get_model():
    global _model
    if _model is None:
        _model = joblib.load(MODEL_PATH)
    return _model


def to_pipeline_row(data) -> dict:
    return {
        "Age": data.age,
        "Sex": SEX_MAP[data.sex],
        "ChestPainType": CP_MAP[data.cp],
        "RestingBP": data.trestbps,
        "Cholesterol": data.chol,
        "FastingBS": data.fbs,
        "RestingECG": RESTECG_MAP[data.restecg],
        "MaxHR": data.thalach,
        "ExerciseAngina": EXANG_MAP[data.exang],
        "Oldpeak": data.oldpeak,
        "ST_Slope": SLOPE_MAP[data.slope],
    }


def risk_from_probability(prob: float) -> Tuple[str, str, str]:
    if prob < 0.40:
        return (
            "Low",
            "Your estimated heart-disease probability is in a lower range. Keep healthy habits and schedule routine checkups.",
            "green",
        )
    if prob < 0.70:
        return (
            "Medium",
            "Some markers suggest elevated risk. Discuss these numbers with a clinician and consider lifestyle changes.",
            "yellow",
        )
    return (
        "High",
        "Several markers point to higher estimated risk. Please consult a cardiologist within 24-48 hours.",
        "red",
    )


def run_prediction(data) -> dict:
    row = to_pipeline_row(data)
    df = pd.DataFrame([row])
    model = get_model()
    prob = float(model.predict_proba(df)[0, 1])
    predicted = int(prob >= 0.5)
    risk, recommendation, color = risk_from_probability(prob)
    confidence = round(max(prob, 1 - prob) * 100, 1)
    return {
        "probability": round(prob, 4),
        "prediction": predicted,
        "risk_level": risk,
        "color": color,
        "confidence": confidence,
        "recommendation": recommendation,
        "disclaimer": "This is not a final medical diagnosis, please consult a doctor",
        "model_input": row,
        "clinical_extras": {
            "ca": data.ca,
            "thal": data.thal,
            "thal_label": THAL_MAP.get(data.thal, "unknown"),
        },
    }
