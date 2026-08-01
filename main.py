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


@app.route("/", methods=["GET", "POST"])
def index():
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

                return redirect(url_for("index"))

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

        return redirect(url_for("index"))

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
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)