from fastapi import FastAPI
import joblib
import numpy as np
import os
from pydantic import BaseModel

app = FastAPI(title="Pre-Delinquency Risk Engine")

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "ml/artifacts/xgb_model.pkl")
SCALER_PATH = os.path.join(BASE_DIR, "ml/artifacts/scaler.pkl")

# Load model + scaler
model = joblib.load(MODEL_PATH)
scaler = joblib.load(SCALER_PATH)


class CustomerFeatures(BaseModel):
    salary_delay_days: float
    savings_balance_drop_pct: float
    gambling_spend_increase_pct: float
    utility_payment_delay_days: float
    atm_withdrawal_increase_pct: float
    failed_autodebit_count: int


@app.get("/")
def health():
    return {"status": "Risk Engine Running"}


@app.post("/predict")
def predict(features: CustomerFeatures):
    input_data = np.array([[
        features.salary_delay_days,
        features.savings_balance_drop_pct,
        features.gambling_spend_increase_pct,
        features.utility_payment_delay_days,
        features.atm_withdrawal_increase_pct,
        features.failed_autodebit_count
    ]])

    input_scaled = scaler.transform(input_data)

    probability = model.predict_proba(input_scaled)[0][1]
    prediction = int(probability > 0.5)

    return {
        "risk_probability": float(round(probability, 4)),
        "risk_label": prediction
    }
