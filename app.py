from flask import Flask, render_template, request, redirect, url_for
from services.llm_service import generate_feedback

app = Flask(__name__)

# 1. Shows the input form
@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")

# 2. Receives the form data, calls the LLM, and loads results.html
@app.route("/results", methods=["POST"])
def results():
    submission = request.form.get("submission", "").strip()
    
    # If someone submits blank text, send them back to the home page
    if not submission:
        return redirect(url_for("index"))

    feedback = generate_feedback(submission)
    return render_template("results.html", submission=submission, feedback=feedback)

if __name__ == "__main__":
    app.run(debug=True)
