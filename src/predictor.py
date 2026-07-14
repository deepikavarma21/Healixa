"""
predictor.py
------------
Loads the trained LSTM model once and exposes a simple predict() function
that turns a single day's raw user inputs into the full HealthTrack AI
result: current score, status, multi-day trend outlook, and a tailored
recommendation.
"""

import os
import numpy as np

from src.preprocessing import (
    encode_single_entry,
    status_from_score,
    recommendation_from_status,
    trend_from_status,
)

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(PROJECT_ROOT, "models", "lstm_health_model.keras")

_model = None


def _get_model():
    global _model
    if _model is None:
        from tensorflow import keras

        _model = keras.models.load_model(MODEL_PATH)
    return _model


def predict(entry: dict) -> dict:
    """
    entry: dict with keys
        Body_Temperature_F, Sleep_Hours, Water_Intake_L, Stress_Level,
        Energy_Level ('Low'/'Medium'/'High'),
        Symptoms ('None'/'Mild'/'Moderate'/'Severe'),
        Exercise_Minutes

    returns dict with keys:
        score (0-100 float), status (str), trend (dict {3,5,7: str}),
        recommendation (str)
    """
    model = _get_model()
    X = encode_single_entry(entry)
    X = X.reshape((1, X.shape[1], 1))

    raw_pred = model.predict(X, verbose=0)[0][0]
    score = float(np.clip(raw_pred * 100.0, 0, 100))

    status = status_from_score(score)
    trend = trend_from_status(status)
    symptoms = entry.get("Symptoms", "None") or "None"
    recommendation = recommendation_from_status(status, symptoms)

    return {
        "score": round(score, 1),
        "status": status,
        "trend": trend,
        "recommendation": recommendation,
    }
