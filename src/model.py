"""
model.py
--------
Defines the LSTM architecture used to predict the Current Health Score
from a user's daily inputs.

The 7 daily inputs (temperature, sleep, water, stress, energy, symptoms,
exercise) are treated as a short sequence and fed through stacked LSTM
layers, letting the network learn interactions between consecutive health
signals the same way it would learn patterns across consecutive days once
more longitudinal data is collected.
"""

from tensorflow import keras
from tensorflow.keras import layers


def build_lstm_model(n_features: int = 7) -> keras.Model:
    inputs = keras.Input(shape=(n_features, 1), name="daily_health_sequence")

    x = layers.LSTM(64, return_sequences=True, name="lstm_1")(inputs)
    x = layers.Dropout(0.2)(x)
    x = layers.LSTM(32, name="lstm_2")(x)
    x = layers.Dropout(0.2)(x)

    x = layers.Dense(32, activation="relu")(x)
    x = layers.Dense(16, activation="relu")(x)

    output = layers.Dense(1, activation="sigmoid", name="health_score")(x)

    model = keras.Model(inputs=inputs, outputs=output, name="HealthTrack_LSTM")
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=0.001),
        loss="mse",
        metrics=["mae"],
    )
    return model
