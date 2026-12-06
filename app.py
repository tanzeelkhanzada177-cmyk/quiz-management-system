from flask import Flask, render_template, request, redirect, session, url_for
import random

app = Flask(__name__)
app.secret_key = "quiz-secret-123"

# --- Questions Data ---
questions = [
    {"q": "Which data structure uses LIFO?", "options": ["Queue", "Stack", "Array", "Tree"], "ans": 1},
    {"q": "Which data structure uses FIFO?", "options": ["Stack", "Queue", "Linked List", "Graph"], "ans": 1},
    {"q": "Time complexity of Binary Search?", "options": ["O(n)", "O(n^2)", "O(log n)", "O(1)"], "ans": 2},
    {"q": "Which is non-linear data structure?", "options": ["Array", "Linked List", "Tree", "Stack"], "ans": 2},
    {"q": "Top of Stack is accessed by?", "options": ["Push", "Pop", "Peek", "Delete"], "ans": 2},
]

results = []
ADMIN_PASSWORD = "admin123"
QUIZ_TIME = 300  # Default 5 Minutes = 300 seconds

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form.get("name")
        roll = request.form.get("roll")
        if not name or not roll:
            return render_template("index.html", error="Please enter Name and Roll Number")

        # SHUFFLE LOGIC - Har student ko alag order me questions
        shuffled = questions.copy()
        random.shuffle(shuffled)

        session["name"] = name
        session["roll"] = roll
        session["shuffled_questions"] = shuffled
        session["current"] = 0
        session["answers"] = [-1] * len(shuffled)
        session["time_left"] = QUIZ_TIME
        return redirect(url_for("quiz"))
    return render_template("index.html")

@app.route("/quiz", methods=["GET", "POST"])
def quiz():
    if "name" not in session:
        return redirect(url_for("index"))

    qs = session["shuffled_questions"]
    current = session["current"]
    answers = session["answers"]

    if request.method == "POST":
        selected = request.form.get("option")
        if selected is not None:
            answers[current] = int(selected)
            session["answers"] = answers

        action = request.form.get("action")
        if action == "next" and current < len(qs) - 1:
            session["current"] = current + 1
        elif action == "prev" and current > 0:
            session["current"] = current - 1
        elif action == "submit":
            return redirect(url_for("result"))
        return redirect(url_for("quiz"))

    return render_template(
        "quiz.html",
        q=qs[current],
        q_no=current + 1,
        total=len(qs),
        selected=answers[current],
        time_left=session.get("time_left", QUIZ_TIME),
        name=session["name"]
    )

@app.route("/result")
def result():
    if "name" not in session:
        return redirect(url_for("index"))

    qs = session["shuffled_questions"]
    answers = session["answers"]
    score = 0
    review = []

    for i, qq in enumerate(qs):
        correct = answers[i] == qq["ans"]
        if correct:
            score += 1
        review.append({
            "q": qq["q"],
            "options": qq["options"],
            "your": answers[i],
            "correct": qq["ans"]
        })

    percent = round((score / len(qs)) * 100) if qs else 0
    results.append({
        "name": session["name"],
        "roll": session["roll"],
        "score": score,
        "total": len(qs),
        "percent": percent
    })
    return render_template(
        "result.html",
        score=score,
        total=len(qs),
        percent=percent,
        review=review,
        name=session["name"]
    )

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        if request.form.get("password") == ADMIN_PASSWORD:
            session["admin"] = True
        else:
            return render_template(
                "admin.html",
                error="Wrong Password!",
                results=results,
                questions=questions,
                need_login=True,
                quiz_time=QUIZ_TIME // 60
            )

    if not session.get("admin"):
        return render_template(
            "admin.html",
            need_login=True,
            results=results,
            questions=questions,
            quiz_time=QUIZ_TIME // 60
        )

    return render_template(
        "admin.html",
        results=results,
        questions=questions,
        quiz_time=QUIZ_TIME // 60
    )

@app.route("/admin/add", methods=["POST"])
def add_q():
    q = request.form.get("q")
    o1 = request.form.get("o1")
    o2 = request.form.get("o2")
    o3 = request.form.get("o3")
    o4 = request.form.get("o4")
    ans = int(request.form.get("ans"))
    questions.append({"q": q, "options": [o1, o2, o3, o4], "ans": ans})
    return redirect(url_for("admin"))

@app.route("/admin/delete/<int:id>")
def delete_q(id):
    if 0 <= id < len(questions):
        questions.pop(id)
    return redirect(url_for("admin"))

@app.route("/admin/set_time", methods=["POST"])
def set_time():
    global QUIZ_TIME
    minutes = request.form.get("minutes")
    if minutes:
        QUIZ_TIME = int(minutes) * 60  # Minute ko Second me badla
    return redirect(url_for("admin"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)