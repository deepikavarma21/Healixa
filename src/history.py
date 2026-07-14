"""
history.py
----------
Persists each daily check-in + prediction to a per-user CSV under
/outputs so the dashboard can plot trends over time across sessions.
"""

import os
import pandas as pd
from datetime import datetime

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUTS_DIR = os.path.join(PROJECT_ROOT, "outputs")

COLUMNS = [
    "Date",
    "Body_Temperature_F",
    "Sleep_Hours",
    "Water_Intake_L",
    "Stress_Level",
    "Energy_Level",
    "Symptoms",
    "Exercise_Minutes",
    "Health_Score",
    "Health_Status",
]


def _history_path(user: str) -> str:
    safe = "".join(c for c in user if c.isalnum() or c in ("_", "-")) or "guest"
    return os.path.join(OUTPUTS_DIR, f"{safe}_history.csv")


def load_history(user: str) -> pd.DataFrame:
    path = _history_path(user)
    if os.path.exists(path):
        return pd.read_csv(path, parse_dates=["Date"])
    return pd.DataFrame(columns=COLUMNS)


def append_entry(user: str, entry: dict, result: dict) -> pd.DataFrame:
    os.makedirs(OUTPUTS_DIR, exist_ok=True)
    df = load_history(user)
    row = {
        "Date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "Body_Temperature_F": entry["Body_Temperature_F"],
        "Sleep_Hours": entry["Sleep_Hours"],
        "Water_Intake_L": entry["Water_Intake_L"],
        "Stress_Level": entry["Stress_Level"],
        "Energy_Level": entry["Energy_Level"],
        "Symptoms": entry.get("Symptoms", "None") or "None",
        "Exercise_Minutes": entry["Exercise_Minutes"],
        "Health_Score": result["score"],
        "Health_Status": result["status"],
    }
    df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    df.to_csv(_history_path(user), index=False)
    return df
