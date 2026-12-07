"""Loads the stress model once at startup, makes predictions and explains them."""
import pickle
from pathlib import Path

import numpy as np
import pandas as pd

MODEL_PATH = Path(__file__).resolve().parent.parent / "pickles" / "student_stress_rf_model.pkl"

# The model's classes, in order: 0 = low, 1 = moderate, 2 = high.
LEVEL_KEYS = {0: "low", 1: "moderate", 2: "high"}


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
    """answers: dict of feature name -> number.

    Returns the predicted level (0-2), the probability of each level, and how
    much each answer pushed the prediction up or down (see _contributions).
    """
    row = [answers[name] for name in FEATURES]
    probabilities = _model.predict_proba(pd.DataFrame([row], columns=FEATURES))[0]
    classes = [int(c) for c in _model.classes_]

    return {
        "level": classes[int(probabilities.argmax())],
        "probabilities": {c: float(p) for c, p in zip(classes, probabilities)},
        "contributions": _contributions(row, classes),
    }


def _contributions(row, classes):
    """How much each answer moved the prediction, per feature.

    Every split in a decision tree moves the class probabilities from the
    parent node's to the child node's. Charging that change to the feature the
    tree split on, and averaging over all trees, splits the prediction exactly
    into: (training-data average) + (one contribution per feature).

    We report each contribution on a single "stress" scale: its effect on the
    expected stress level (0 = low, 1 = moderate, 2 = high). Positive values
    pushed the prediction toward higher stress, negative toward lower.
    """
    x = np.asarray(row, dtype=np.float32)  # trees compare in float32
    totals = np.zeros((len(FEATURES), len(classes)))

    for tree in _model.estimators_:
        t = tree.tree_
        node = 0
        prev = t.value[0, 0] / t.value[0, 0].sum()
        while t.children_left[node] != -1:  # -1 marks a leaf
            feature = t.feature[node]
            if x[feature] <= t.threshold[node]:
                node = t.children_left[node]
            else:
                node = t.children_right[node]
            probs = t.value[node, 0] / t.value[node, 0].sum()
            totals[feature] += probs - prev
            prev = probs

    per_feature = totals / len(_model.estimators_) @ np.array(classes, dtype=float)
    return {name: float(v) for name, v in zip(FEATURES, per_feature)}
