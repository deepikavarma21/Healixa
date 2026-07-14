"""
preprocessing.py
-----------------
Handles loading and cleaning of the HealthTrack AI dataset, plus the
encoding logic shared between training and inference so that the exact
same transformations are applied at prediction time.
"""

import numpy as np
import pandas as pd

# ---- Fixed feature ordering used everywhere (model input contract) -------
FEATURE_COLUMNS = [
    "Body_Temperature_F",
    "Sleep_Hours",
    "Water_Intake_L",
    "Stress_Level",
    "Energy_Level",
    "Symptoms",
    "Exercise_Minutes",
]

# Category -> numeric encodings (derived from the dataset's own vocabulary)
ENERGY_MAP = {"Low": 0, "Medium": 1, "High": 2}
SYMPTOM_MAP = {"None": 0, "Mild": 1, "Moderate": 2, "Severe": 3}

# Normalisation ranges used to scale raw inputs into ~[0, 1] before the LSTM.
# Chosen from realistic physiological / lifestyle bounds (not just the
# dataset's min/max) so the model behaves sensibly on unseen values too.
FEATURE_RANGES = {
    "Body_Temperature_F": (95.0, 104.0),
    "Sleep_Hours": (0.0, 12.0),
    "Water_Intake_L": (0.0, 5.0),
    "Stress_Level": (1, 10),
    "Energy_Level": (0, 2),
    "Symptoms": (0, 3),
    "Exercise_Minutes": (0, 120),
}


def load_raw_dataset(path: str) -> pd.DataFrame:
    """Load the raw Excel dataset and clean up missing symptom entries."""
    df = pd.read_excel(path)
    df["Symptoms"] = df["Symptoms"].fillna("None")
    return df


def encode_features(df: pd.DataFrame) -> np.ndarray:
    """Encode the 7 raw feature columns into a numeric matrix (N, 7)."""
    df = df.copy()
    df["Energy_Level"] = df["Energy_Level"].map(ENERGY_MAP)
    df["Symptoms"] = df["Symptoms"].map(SYMPTOM_MAP)
    return df[FEATURE_COLUMNS].to_numpy(dtype=np.float32)


def scale_features(raw: np.ndarray) -> np.ndarray:
    """Min-max scale a (N, 7) raw feature matrix into ~[0, 1] using fixed
    physiological ranges (NOT fit from the data, so it generalises to any
    single day the user enters, even outside the training distribution)."""
    scaled = np.zeros_like(raw, dtype=np.float32)
    for i, col in enumerate(FEATURE_COLUMNS):
        lo, hi = FEATURE_RANGES[col]
        scaled[:, i] = np.clip((raw[:, i] - lo) / (hi - lo), 0.0, 1.0)
    return scaled


def encode_single_entry(entry: dict) -> np.ndarray:
    """Encode a single user-submitted daily entry (dict) into a scaled
    (1, 7) feature array ready for the model."""
    row = {
        "Body_Temperature_F": entry["Body_Temperature_F"],
        "Sleep_Hours": entry["Sleep_Hours"],
        "Water_Intake_L": entry["Water_Intake_L"],
        "Stress_Level": entry["Stress_Level"],
        "Energy_Level": ENERGY_MAP[entry["Energy_Level"]],
        "Symptoms": SYMPTOM_MAP[entry.get("Symptoms", "None") or "None"],
        "Exercise_Minutes": entry["Exercise_Minutes"],
    }
    raw = np.array([[row[c] for c in FEATURE_COLUMNS]], dtype=np.float32)
    return scale_features(raw)


def status_from_score(score: float) -> str:
    """Deterministic score -> status bucketing (matches source dataset)."""
    if score >= 85:
        return "Healthy"
    elif score >= 70:
        return "Mild Risk"
    elif score >= 50:
        return "Moderate Risk"
    else:
        return "High Risk"


def recommendation_from_status(status: str, symptoms: str = "None") -> str:
    """Deterministic status -> recommendation text (matches source dataset),
    with a small personalization bump when symptoms are severe."""
    base = {
        "Healthy": "Maintain healthy routine.",
        "Mild Risk": "Drink more water, sleep well, continue light exercise.",
        "Moderate Risk": "Rest well, hydrate, monitor symptoms.",
        "High Risk": "Seek medical advice if symptoms persist.",
    }[status]
    if symptoms == "Severe" and status != "High Risk":
        return "Seek medical advice if symptoms persist."
    return base


# Trend trajectory derived empirically from the dataset: conditions further
# in the future skew toward "Improve" (steady recovery assumption), while
# nearer-term outlook mirrors the current status more closely.
TREND_MAP = {
    "Healthy":       {"3": "Improve", "5": "Improve", "7": "Improve"},
    "Mild Risk":     {"3": "Stable",  "5": "Improve", "7": "Improve"},
    "Moderate Risk": {"3": "Stable",  "5": "Stable",  "7": "Improve"},
    "High Risk":     {"3": "Worsen",  "5": "Stable",  "7": "Stable"},
}


def trend_from_status(status: str) -> dict:
    return TREND_MAP[status]
