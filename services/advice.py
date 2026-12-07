"""Turns a model prediction into what the results page shows:
the level, what drove it, and tips based on the person's own answers."""
from services.model_service import LEVEL_KEYS
from services.questions import FIELDS_BY_NAME, format_answer

LEVELS = {
    "low": {
        "label": "Low Stress",
        "summary": "Your answers look like those of students who reported low stress. "
                   "Keep doing what's working.",
    },
    "moderate": {
        "label": "Moderate Stress",
        "summary": "Your answers look like those of students who reported moderate stress. "
                   "Some areas may be worth paying attention to.",
    },
    "high": {
        "label": "High Stress",
        "summary": "Your answers look like those of students who reported high stress. "
                   "It's worth taking seriously and reaching out for support.",
    },
}

# Tips triggered by specific answers, most important first.
# Each entry: (condition on answers, tip text built from answers).
PERSONAL_TIPS = [
    (lambda a: a["anxiety_score"] >= 7 or a["depression_score"] >= 7,
     lambda a: "You rated your anxiety or low mood 7 or higher. Talking to a counselor can "
               "really help, and campus counseling is usually free for students."),
    (lambda a: a["missed_submissions_count"] >= 2,
     lambda a: f"You've missed {a['missed_submissions_count']:g} assignments. Email your "
               "instructors this week. Most would rather help you make a plan to catch up "
               "than see you fall further behind."),
    (lambda a: a["burnout_score"] >= 7,
     lambda a: f"Burnout at {a['burnout_score']:g}/10 is a sign to ease off where you can. "
               "Pick one thing to drop or postpone this week."),
    (lambda a: a["sleep_hours_per_day"] < 7,
     lambda a: f"You're sleeping about {a['sleep_hours_per_day']:g} hours a night. Most "
               "students need 7–9, and even 30 extra minutes helps mood and focus."),
    (lambda a: a["attendance_rate"] < 80,
     lambda a: f"Your attendance is {a['attendance_rate']:g}%. Going to class, even when you're "
               "behind, makes it easier to keep up and to ask for help."),
    (lambda a: a["social_support_score"] <= 4,
     lambda a: f"You rated your support {a['social_support_score']:g}/10. Reaching out to just "
               "one person, like a friend, classmate, family member or campus group, can make "
               "a real difference."),
    (lambda a: a["study_load"] >= 18 or a["academic_pressure_score"] >= 8,
     lambda a: "Your course load or school pressure is high. An advisor can help you look at "
               "whether your schedule is realistic this term."),
    (lambda a: a["study_hours_per_week"] >= 40,
     lambda a: f"{a['study_hours_per_week']:g} study hours a week is a lot. Schedule real "
               "breaks; rest helps what you study actually stick."),
]

# Used to fill in when fewer personal tips apply.
GENERAL_TIPS = {
    "low": [
        "Keep your sleep routine steady, even around exams.",
        "Stay connected with friends and family.",
        "Check in with yourself again when deadlines start piling up.",
    ],
    "moderate": [
        "Break big assignments into small steps and put them on a calendar.",
        "Build in short breaks: a walk, exercise or time away from screens.",
        "Talk to a friend, family member or advisor about what's weighing on you.",
    ],
    "high": [
        "Talk to someone you trust soon, and consider your campus counseling center.",
        "Protect your sleep. Being short on sleep makes everything else feel harder.",
        "Look for anything you can drop or postpone for now.",
    ],
}

MAX_TIPS = 4
MAX_DRIVERS = 4          # per direction
MIN_DRIVER_EFFECT = 0.05  # hide small effects; they are mostly noise (scale: 0 = low ... 2 = high)


def build_result(prediction, answers):
    key = LEVEL_KEYS[prediction["level"]]
    return {
        "key": key,
        **LEVELS[key],
        "probabilities": [
            {"key": LEVEL_KEYS[c], "label": LEVELS[LEVEL_KEYS[c]]["label"], "value": p}
            for c, p in prediction["probabilities"].items()
        ],
        "drivers": _drivers(prediction["contributions"], answers),
        "tips": _tips(key, answers),
    }


def _drivers(contributions, answers):
    """The answers that moved the result most, split into 'raised' and 'lowered' stress."""
    ranked = sorted(contributions.items(), key=lambda item: abs(item[1]), reverse=True)
    biggest = abs(ranked[0][1]) or 1

    def rows(sign):
        return [
            {
                "label": FIELDS_BY_NAME[name]["short"],
                "answer": format_answer(name, answers[name]),
                "width": round(abs(effect) / biggest * 100, 1),
            }
            for name, effect in ranked
            if effect * sign >= MIN_DRIVER_EFFECT
        ][:MAX_DRIVERS]

    return {"up": rows(+1), "down": rows(-1)}


def _tips(key, answers):
    tips = [text(answers) for applies, text in PERSONAL_TIPS if applies(answers)][:MAX_TIPS]
    for tip in GENERAL_TIPS[key]:
        if len(tips) >= MAX_TIPS:
            break
        tips.append(tip)
    return tips
