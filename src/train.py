"""
train.py
--------
Trains the HealthTrack AI LSTM model on the provided dataset and saves
the trained model + a small metadata file into /models.

Run from the project root:
    python -m src.train
"""

import os
import json
import numpy as np
from sklearn.model_selection import train_test_split

from src.preprocessing import load_raw_dataset, encode_features, scale_features

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(PROJECT_ROOT, "data", "health_dataset.xlsx")
MODEL_DIR = os.path.join(PROJECT_ROOT, "models")
MODEL_PATH = os.path.join(MODEL_DIR, "lstm_health_model.keras")
METRICS_PATH = os.path.join(MODEL_DIR, "training_metrics.json")


def main():
    from src.model import build_lstm_model

    os.makedirs(MODEL_DIR, exist_ok=True)

    print("Loading dataset...")
    df = load_raw_dataset(DATA_PATH)
    raw = encode_features(df)
    X = scale_features(raw)
    y = (df["Current_Health_Score"].to_numpy(dtype=np.float32)) / 100.0

    X = X.reshape((X.shape[0], X.shape[1], 1))  # (N, 7, 1) for LSTM

    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.15, random_state=42
    )

    print(f"Train: {X_train.shape[0]} samples | Val: {X_val.shape[0]} samples")

    model = build_lstm_model(n_features=X.shape[1])
    model.summary()

    from tensorflow import keras

    callbacks = [
        keras.callbacks.EarlyStopping(
            monitor="val_loss", patience=15, restore_best_weights=True
        ),
        keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss", factor=0.5, patience=6, min_lr=1e-5
        ),
    ]

    history = model.fit(
        X_train,
        y_train,
        validation_data=(X_val, y_val),
        epochs=150,
        batch_size=16,
        callbacks=callbacks,
        verbose=2,
    )

    val_loss, val_mae = model.evaluate(X_val, y_val, verbose=0)
    val_mae_points = val_mae * 100  # back to 0-100 score scale
    print(f"Validation MAE: {val_mae_points:.2f} health-score points")

    model.save(MODEL_PATH)
    with open(METRICS_PATH, "w") as f:
        json.dump(
            {
                "val_mae_points": float(val_mae_points),
                "val_loss": float(val_loss),
                "epochs_trained": len(history.history["loss"]),
                "train_samples": int(X_train.shape[0]),
                "val_samples": int(X_val.shape[0]),
            },
            f,
            indent=2,
        )
    print(f"Model saved to {MODEL_PATH}")


if __name__ == "__main__":
    main()
