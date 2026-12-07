# Are You Stressed? Let's Find Out!

A Flask web app that estimates a student's stress level (low, moderate or high)
from ten questions, using a random forest model trained on the
[Student Early Stress Detection](https://www.kaggle.com/datasets/rishavraj1232/student-early-stress-detection)
dataset. The results page shows the predicted level, which answers drove it, and
tips based on the answers.

It's a student project, not a medical tool.

## Setup

You need **Python 3.10–3.13**. The model was saved with scikit-learn 1.6.1,
which doesn't install on Python 3.14 or newer.

```bash
python3.12 -m venv venv          # or: uv venv --python 3.12 venv
source venv/bin/activate
pip install -r requirements.txt
```

### Get the model file

The model (`student_stress_rf_model.pkl`, about 420 MB) is **not in git**; it's
too large for GitHub. Get it from the team, or run the
[Colab notebook](https://colab.research.google.com/drive/1Vf_3jPNSoViuzm8eCWFWoiaxB72j3vzH?usp=sharing)
and download it. Then put it here:

```
pickles/student_stress_rf_model.pkl
```

To check you have the right model:

```bash
cd pickles && python pickle_test.py
# Expect: Predicted Stress Class: 2 (High Stress)
```

## Run

```bash
source venv/bin/activate
python app.py
```

Open http://127.0.0.1:5000. Startup takes a few seconds while the model loads.

## Project layout

```
app.py                     Routes: "/" shows the form, "/results" shows the prediction
services/
  questions.py             The form's questions, ranges and validation
  model_service.py         Loads the model; predict() and the per-answer breakdown
  advice.py                Result text, "what's behind this result", personalized tips
  llm_service.py           Placeholder for optional Gemini feedback (not used yet)
templates/                 base.html (layout), index.html (form), results.html
static/style.css           All styling
pickles/                   Model file (not in git) and pickle_test.py
using_the_model.md         How the model is packaged, with a test case
```

### Common changes

- **Question wording, ranges or defaults:** edit `services/questions.py`. Each
  field's `name` must match a model feature; the app refuses to start if they
  don't match.
- **Tips and result text:** edit `services/advice.py`. Personalized tips are
  `(condition, text)` pairs in `PERSONAL_TIPS`, checked in order.

## How the results are computed

- **Stress level:** the model's `predict_proba`. The bars show each level's
  probability. This model is very confident, so 100% is common.
- **What's behind this result:** each decision tree routes the answers from its
  root to a leaf, and every split along the way changes the predicted
  probabilities. Charging each change to the feature that split, and averaging
  over all 500 trees, splits the prediction exactly into the training-data
  average plus one contribution per answer. These are shown on one scale
  (expected stress level, 0–2), and effects under 0.05 are hidden.
- **Tips:** rules on the raw answers (for example, sleep under 7 hours triggers a
  sleep tip), topped up with general tips for the predicted level.

## Known model quirks

- Higher **school pressure** slightly *lowers* the predicted stress for some
  students. That's a pattern in the training data, not a bug in the app, so it
  can show up under "Pushed your stress up" with a low score.
- The input ranges were read from the model's split thresholds (the values it
  saw in training). `study_load` is assumed to be credit hours.
