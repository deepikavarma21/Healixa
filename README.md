# 💠 HealthTrack AI — Multi-Day Health Condition Predictor

A deep-learning powered health monitoring app that forecasts your health condition
over the next **3, 5, and 7 days** using just 7 simple daily inputs — no lab reports
or medical records required.

![status](https://img.shields.io/badge/model-LSTM-FDA481) ![status](https://img.shields.io/badge/framework-Streamlit-242E49)

## ✨ Features

- **7 simple daily inputs**: body temperature, sleep hours, water intake, stress
  level, energy level, symptom severity, exercise duration.
- **LSTM deep learning model** (TensorFlow/Keras) predicts a **Current Health
  Score (0–100)**.
- Automatic classification into **Healthy / Mild Risk / Moderate Risk / High Risk**.
- **3, 5 & 7-day outlook** (Improve / Stable / Worsen) for each check-in.
- **Personalized recommendations** based on your current status and symptoms.
- **Premium animated dashboard** — score gauge, trend cards, history charts,
  built with a custom dark theme matching the project's color palette.
- Per-user check-in history stored locally in `/outputs`, so trends build up
  over time.

## 📂 Folder Structure

```
HealthTrack_AI/
├── assets/               # CSS theme (premium dark UI, animations)
│   └── style.css
├── data/                 # Training dataset
│   └── health_dataset.xlsx
├── models/                # Trained LSTM model + training metrics
│   ├── lstm_health_model.keras
│   └── training_metrics.json
├── outputs/               # Per-user check-in history (auto-generated CSVs)
├── src/                   # Application source code
│   ├── __init__.py
│   ├── preprocessing.py   # Encoding, scaling, rule-based mappings
│   ├── model.py            # LSTM architecture definition
│   ├── train.py             # Training script
│   ├── predictor.py         # Inference wrapper
│   └── history.py            # Check-in history persistence
├── app.py                  # Streamlit application (entry point)
├── requirements.txt
└── README.md
```

## 🚀 Getting Started

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. (Optional) Retrain the model
A trained model is already included in `models/`. To retrain from scratch:
```bash
python -m src.train
```

### 3. Run the app
```bash
streamlit run app.py
```
Then open the local URL Streamlit prints (usually `http://localhost:8501`).

## 🧠 How It Works

1. **Input** — You enter today's 7 health metrics in the *Daily Check-in* tab.
2. **Encoding** — Categorical fields (energy level, symptom severity) are
   numerically encoded; all 7 features are scaled to a common range.
3. **LSTM Inference** — The scaled features are passed through a 2-layer
   stacked LSTM network, trained on 1,000 labeled daily health records, which
   outputs a continuous **Health Score (0–100)**.
4. **Status & Outlook** — The score is mapped to a risk status, and a
   3/5/7-day trend outlook plus tailored recommendation are generated.
5. **Dashboard** — Every check-in is saved, so the *Dashboard* tab can chart
   your score trend, status distribution, and sleep/stress patterns over time.

## 🎨 Color Palette

| Swatch | Hex | Usage |
|---|---|---|
| ![#181A2F](https://placehold.co/14x14/181A2F/181A2F.png) | `#181A2F` | App background |
| ![#242E49](https://placehold.co/14x14/242E49/242E49.png) | `#242E49` | Cards / panels |
| ![#37415C](https://placehold.co/14x14/37415C/37415C.png) | `#37415C` | Borders / inputs |
| ![#FDA481](https://placehold.co/14x14/FDA481/FDA481.png) | `#FDA481` | Primary accent |
| ![#B4182D](https://placehold.co/14x14/B4182D/B4182D.png) | `#B4182D` | Risk / alerts |
| ![#54162B](https://placehold.co/14x14/54162B/54162B.png) | `#54162B` | Deep accent |

## ⚠️ Disclaimer

HealthTrack AI is an educational/demo project and **not a substitute for
professional medical advice, diagnosis, or treatment**. Always consult a
qualified healthcare provider for medical concerns.
