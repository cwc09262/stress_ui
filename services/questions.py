"""The questions on the form, and validation of the answers.

Each field's `name` must match one of the model's features.
Ranges come from the training data (read from the model's split thresholds).
"""

GROUPS = [
    {
        "key": "feelings",
        "title": "How you've been feeling",
        "intro": "Rate each from 0 to 10. Go with your first instinct.",
        "fields": [
            {"name": "burnout_score", "kind": "slider",
             "label": "How burned out do you feel?",
             "low": "Not at all", "high": "Completely",
             "min": 0, "max": 10, "step": 0.5, "default": 5},
            {"name": "anxiety_score", "kind": "slider",
             "label": "How anxious have you been feeling?",
             "low": "Calm", "high": "Extremely anxious",
             "min": 0, "max": 10, "step": 0.5, "default": 5},
            {"name": "depression_score", "kind": "slider",
             "label": "How low or down have you been feeling?",
             "low": "Not at all", "high": "Very down",
             "min": 0, "max": 10, "step": 0.5, "default": 5},
            {"name": "academic_pressure_score", "kind": "slider",
             "label": "How much pressure do you feel from school?",
             "low": "None", "high": "Overwhelming",
             "min": 0, "max": 10, "step": 1, "default": 5, "integer": True},
            {"name": "social_support_score", "kind": "slider",
             "label": "How supported do you feel by friends and family?",
             "low": "Not supported", "high": "Very supported",
             "min": 0, "max": 10, "step": 0.5, "default": 5},
        ],
    },
    {
        "key": "habits",
        "title": "Your week",
        "intro": "A typical week this term.",
        "fields": [
            {"name": "study_hours_per_week", "kind": "number",
             "label": "Study hours per week", "unit": "hrs",
             "min": 0, "max": 80, "step": 0.5, "default": 20},
            {"name": "sleep_hours_per_day", "kind": "number",
             "label": "Sleep per night", "unit": "hrs",
             "min": 0, "max": 14, "step": 0.5, "default": 7},
        ],
    },
    {
        "key": "classes",
        "title": "Your classes",
        "intro": "For the current term.",
        "fields": [
            {"name": "study_load", "kind": "number",
             "label": "Course load", "unit": "credits",
             "hint": "Credit hours you're taking.",
             "min": 0, "max": 40, "step": 1, "default": 15, "integer": True},
            {"name": "attendance_rate", "kind": "number",
             "label": "Class attendance", "unit": "%",
             "min": 0, "max": 100, "step": 0.1, "default": 90},
            {"name": "missed_submissions_count", "kind": "number",
             "label": "Missed assignments", "unit": "",
             "hint": "Assignments not turned in this term.",
             "min": 0, "max": 50, "step": 1, "default": 0, "integer": True},
        ],
    },
]

FIELDS = [field for group in GROUPS for field in group["fields"]]


def parse_answers(source):
    """Validate submitted answers. Returns (answers, errors), both keyed by field name."""
    answers, errors = {}, {}
    for field in FIELDS:
        name = field["name"]
        raw = (source.get(name) or "").strip()
        if not raw:
            errors[name] = "Please answer this one."
            continue
        try:
            value = float(raw)
        except ValueError:
            errors[name] = "Enter a number."
            continue
        if not field["min"] <= value <= field["max"]:
            errors[name] = f"Enter a number from {field['min']} to {field['max']}."
        elif field.get("integer") and not value.is_integer():
            errors[name] = "Enter a whole number."
        else:
            answers[name] = value
    return answers, errors


def form_values(source):
    """Values to pre-fill the form with: what was submitted, else the defaults."""
    return {f["name"]: source.get(f["name"], f["default"]) for f in FIELDS}
