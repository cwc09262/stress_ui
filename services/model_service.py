"""Loads the stress model once at startup and turns answers into a prediction."""
import pickle
from pathlib import Path

import pandas as pd

MODEL_PATH = Path(__file__).resolve().parent.parent / "pickles" / "student_stress_rf_model.pkl"

# What each class the model predicts means, and what we show for it.
LEVELS = {
    0: {
        "key": "low",
        "label": "Low Stress",
        "summary": "Your answers look like those of students who reported low stress. "
                   "Keep doing what's working.",
        "tips": [
            "Keep your sleep routine steady, even around exams.",
            "Stay connected with friends and family.",
            "Check in with yourself again when deadlines start piling up.",
        ],
    },
    1: {
        "key": "moderate",
        "label": "Moderate Stress",
        "summary": "Your answers look like those of students who reported moderate stress. "
                   "Some areas may be worth paying attention to.",
        "tips": [
            "Aim for 7–9 hours of sleep. It affects mood and focus more than extra study time.",
            "Break big assignments into small steps and put them on a calendar.",
            "Talk to a friend, family member or advisor about what's weighing on you.",
            "Build in short breaks: a walk, exercise or time away from screens.",
        ],
    },
    2: {
        "key": "high",
        "label": "High Stress",
        "summary": "Your answers look like those of students who reported high stress. "
                   "It's worth taking seriously and reaching out for support.",
        "tips": [
            "Talk to someone you trust soon, and consider your campus counseling center.",
            "If you're behind, email your instructors or advisor. They can often help "
            "with extensions or a plan to catch up.",
            "Protect your sleep. Being short on sleep makes everything else feel harder.",
            "Look for anything you can drop or postpone for now.",
        ],
    },
}


def _load_model():
    if not MODEL_PATH.exists():
        raise RuntimeError(
            f"Model file not found: {MODEL_PATH}\n"
            "Put student_stress_rf_model.pkl in the pickles/ folder. "
            "It isn't stored in git; get it from the team."
        )
    with MODEL_PATH.open("rb") as file:
        payload = pickle.load(file)
    return payload["model"], payload["features"]


_model, FEATURES = _load_model()


def predict(answers):
    """answers: dict of feature name -> number. Returns the level and class probabilities."""
    row = pd.DataFrame([[answers[name] for name in FEATURES]], columns=FEATURES)
    probabilities = _model.predict_proba(row)[0]
    classes = [int(c) for c in _model.classes_]
    level = classes[int(probabilities.argmax())]

    return {
        **LEVELS[level],
        "confidence": float(probabilities.max()),
        "probabilities": [
            {"key": LEVELS[c]["key"], "label": LEVELS[c]["label"], "value": float(p)}
            for c, p in zip(classes, probabilities)
        ],
    }
