import json
import random
import unicodedata
from pathlib import Path
import os

from flask import Flask, redirect, render_template, request, session, url_for


app = Flask(__name__)
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "geoquiz-development-key"
)


def normalize_text(text):
    normalized = unicodedata.normalize("NFKD", text)
    result = ""

    for character in normalized:
        if not unicodedata.combining(character):
            result += character

    result = result.casefold().strip()
    result = result.replace("-", " ")
    result = " ".join(result.split())

    return result


def load_counties():
    project_folder = Path(__file__).parent
    file_path = project_folder / "data" / "romania_counties.json"

    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


counties_data = load_counties()

TRANSLATIONS = {
    "ro": {"title": "GeoQuiz România", "start_title": "Testează-ți cunoștințele despre România", "intro": "Vei primi câte o întrebare pentru fiecare județ. Ai o singură încercare pentru fiecare răspuns.", "name": "Cum te numești?", "name_placeholder": "Exemplu: Roxana", "start": "Începe jocul", "hello": "Bună,", "begin": "Hai să începem.", "question": "Întrebarea", "of": "din", "score": "Scor:", "ask": "Care este reședința județului", "answer": "Răspunsul tău:", "answer_placeholder": "Scrie reședința", "submit": "Trimite răspunsul", "attempt": "Ai o singură încercare pentru această întrebare.", "finished": "Joc terminat", "congrats": "Felicitări,", "final_score": "Scorul tău este:", "review": "Răspunsuri de revăzut", "your_answer": "Răspunsul tău:", "correct": "Răspunsul corect:", "perfect": "Ai răspuns corect la toate întrebările!", "again": "Joacă din nou"},
    "en": {"title": "Romania GeoQuiz", "start_title": "Test your knowledge of Romania", "intro": "You’ll get one question for every county, with one attempt per answer.", "name": "What is your name?", "name_placeholder": "For example: Roxana", "start": "Start the quiz", "hello": "Hi,", "begin": "Let’s get started.", "question": "Question", "of": "of", "score": "Score:", "ask": "What is the county seat of", "answer": "Your answer:", "answer_placeholder": "Type the county seat", "submit": "Submit answer", "attempt": "You have one attempt for this question.", "finished": "Quiz complete", "congrats": "Well done,", "final_score": "Your score:", "review": "Answers to review", "your_answer": "Your answer:", "correct": "Correct answer:", "perfect": "You answered every question correctly!", "again": "Play again"},
}


@app.context_processor
def inject_translations():
    language = session.get("language", "ro")
    return {"t": TRANSLATIONS.get(language, TRANSLATIONS["ro"])}


@app.route("/language", methods=["POST"])
def set_language():
    session["language"] = "en" if session.get("language", "ro") == "ro" else "ro"
    return redirect(request.form.get("next") or url_for("home"))


@app.route("/theme", methods=["POST"])
def set_theme():
    session["theme"] = "light" if session.get("theme", "dark") == "dark" else "dark"
    return redirect(request.form.get("next") or url_for("home"))


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/games")
def games():
    return render_template("games.html")


@app.route("/about")
def about():
    english = session.get("language", "ro") == "en"
    return render_template("info.html", heading="About me" if english else "Despre mine", message="A little corner for my geography projects." if english else "Un mic loc pentru proiectele mele de geografie.")


@app.route("/leaderboard")
def leaderboard():
    english = session.get("language", "ro") == "en"
    return render_template("info.html", heading="Leaderboard" if english else "Clasament", message="Scores will appear here once the leaderboard is ready." if english else "Scorurile vor apărea aici când clasamentul va fi pregătit.")


@app.route("/contact")
def contact():
    english = session.get("language", "ro") == "en"
    return render_template("info.html", heading="Contact", message="You can reach me at boiciuc.roxana@gmail.com." if english else "Îmi poți scrie la boiciuc.roxana@gmail.com.")


@app.route("/quiz", methods=["GET", "POST"])
def quiz():
    # Ecranul de început
    if "player_name" not in session:
        if request.method == "POST":
            player_name = request.form.get("player_name", "").strip()

            if player_name:
                county_order = list(range(len(counties_data)))
                random.shuffle(county_order)

                session["player_name"] = player_name
                session["county_order"] = county_order
                session["current_question"] = 0
                session["score"] = 0
                session["wrong_answers"] = []

                return redirect(url_for("quiz"))

        return render_template("index.html", screen="start")

    player_name = session["player_name"]
    county_order = session["county_order"]
    current_question = session["current_question"]

    # Ecranul final
    if current_question >= len(county_order):
        return render_template(
            "index.html",
            screen="finished",
            player_name=player_name,
            score=session["score"],
            total=len(county_order),
            wrong_answers=session["wrong_answers"],
        )

    county_index = county_order[current_question]
    current_county = counties_data[county_index]

    # Utilizatorul are o singură încercare
    if request.method == "POST":
        user_answer = request.form.get("answer", "").strip()
        correct_answer = current_county["capital"]

        if normalize_text(user_answer) == normalize_text(correct_answer):
            session["score"] += 1
        else:
            wrong_answers = session["wrong_answers"]

            wrong_answers.append(
                {
                    "county": current_county["county"],
                    "user_answer": user_answer or "Fără răspuns",
                    "correct_answer": correct_answer,
                }
            )

            session["wrong_answers"] = wrong_answers

        session["current_question"] += 1

        return redirect(url_for("quiz"))

    return render_template(
        "index.html",
        screen="game",
        player_name=player_name,
        county=current_county["county"],
        question_number=current_question + 1,
        total=len(county_order),
        score=session["score"],
    )


@app.route("/restart", methods=["POST"])
def restart():
    session.clear()
    return redirect(url_for("quiz"))


if __name__ == "__main__":
    app.run(debug=True)
