from flask import Flask, render_template, request, redirect, url_for

from services.advice import build_result
from services.model_service import FEATURES, predict
from services.questions import FIELDS, GROUPS, form_values, format_answer, parse_answers

app = Flask(__name__)

# Catch a mismatch between the form and the model at startup, not on first submit.
_missing = set(FEATURES) ^ {f["name"] for f in FIELDS}
if _missing:
    raise RuntimeError(f"Form fields and model features don't match: {sorted(_missing)}")


app.add_template_global(format_answer)


# 1. Shows the questions. Query-string values (from "Adjust your answers") pre-fill it.
@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", groups=GROUPS,
                           values=form_values(request.args), errors={})


# 2. Validates the answers, runs the model, and shows the result.
@app.route("/results", methods=["GET", "POST"])
def results():
    if request.method == "GET":
        return redirect(url_for("index"))

    answers, errors = parse_answers(request.form)
    if errors:
        return render_template("index.html", groups=GROUPS,
                               values=form_values(request.form), errors=errors), 400

    result = build_result(predict(answers), answers)
    return render_template("results.html", result=result, answers=answers, groups=GROUPS)


if __name__ == "__main__":
    app.run(debug=True)
