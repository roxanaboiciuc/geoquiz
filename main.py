import json
import os
import random
import sqlite3
import time
import unicodedata
from pathlib import Path
from contextlib import closing

from flask import Flask, redirect, render_template, request, session, url_for


app = Flask(__name__)
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "geoquiz-development-key"
)

DATABASE_PATH = Path(
    os.environ.get(
        "DATABASE_PATH",
        str(Path(app.instance_path) / "leaderboard.sqlite3")
    )
)


def get_db_connection():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_leaderboard():
    with closing(get_db_connection()) as connection, connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS leaderboard (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_name TEXT NOT NULL,
                score INTEGER NOT NULL,
                total INTEGER NOT NULL,
                elapsed_seconds INTEGER NOT NULL,
                completed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def save_score(player_name, score, total, elapsed_seconds):
    with closing(get_db_connection()) as connection, connection:
        cursor = connection.execute(
            """
            INSERT INTO leaderboard (player_name, score, total, elapsed_seconds)
            VALUES (?, ?, ?, ?)
            """,
            (player_name, score, total, elapsed_seconds),
        )
        return cursor.lastrowid


def load_leaderboard(limit=10):
    with closing(get_db_connection()) as connection, connection:
        rows = connection.execute(
            """
            SELECT id, player_name, score, total, elapsed_seconds, completed_at
            FROM leaderboard
            ORDER BY score DESC, elapsed_seconds ASC, completed_at ASC, id ASC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]


@app.template_filter("duration")
def format_duration(seconds):
    seconds = max(0, int(seconds))
    minutes, remaining_seconds = divmod(seconds, 60)
    return f"{minutes:02d}:{remaining_seconds:02d}"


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
initialize_leaderboard()

TRANSLATIONS = {
    "ro": {
        "title": "GeoQuiz România",
        "start_title": "Testează-ți cunoștințele despre România",
        "intro": "Vei primi câte o întrebare pentru fiecare județ. Ai o singură încercare pentru fiecare răspuns.",
        "name": "Cum te numești?",
        "name_placeholder": "Exemplu: Roxana",
        "start": "Începe jocul",
        "hello": "Bună,",
        "begin": "Hai să începem.",
        "question": "Întrebarea",
        "of": "din",
        "score": "Scor:",
        "ask": "Care este reședința județului",
        "answer": "Răspunsul tău:",
        "answer_placeholder": "Scrie reședința",
        "submit": "Trimite răspunsul",
        "pass": "Sar peste",
        "passed": "Sărit",
        "hint": "Arată indiciul",
        "hint_starts": "Începe cu litera",
        "hint_words": "cuvânt(e)",
        "time": "Timp:",
        "finished": "Joc terminat",
        "congrats": "Felicitări,",
        "final_score": "Scorul tău:",
        "review": "Răspunsuri de revăzut",
        "your_answer": "Răspunsul tău:",
        "correct": "Răspunsul corect:",
        "perfect": "Ai răspuns corect la toate întrebările!",
        "again": "Joacă din nou",
        "leaderboard": "Clasament — Top 10",
        "rank": "Loc",
        "player": "Jucător",
        "points": "Puncte",
        "time_short": "Timp",
        "percent": "%",
        "leaderboard_empty": "Nu există scoruri încă. Joacă o rundă ca să apari în clasament.",
        "gif_placeholder": "Loc rezervat pentru GIF-ul de final",
    },
    "en": {
        "title": "Romania GeoQuiz",
        "start_title": "Test your knowledge of Romania",
        "intro": "You’ll get one question for every county, with one attempt per answer.",
        "name": "What is your name?",
        "name_placeholder": "For example: Roxana",
        "start": "Start the quiz",
        "hello": "Hi,",
        "begin": "Let’s get started.",
        "question": "Question",
        "of": "of",
        "score": "Score:",
        "ask": "What is the county-seat municipality of",
        "answer": "Your answer:",
        "answer_placeholder": "Type the county seat",
        "submit": "Submit answer",
        "pass": "Pass",
        "passed": "Passed",
        "hint": "Show hint",
        "hint_starts": "Starts with",
        "hint_words": "word(s)",
        "time": "Time:",
        "finished": "Quiz complete",
        "congrats": "Well done,",
        "final_score": "Your score:",
        "review": "Answers to review",
        "your_answer": "Your answer:",
        "correct": "Correct answer:",
        "perfect": "You answered every question correctly!",
        "again": "Play again",
        "leaderboard": "Leaderboard — Top 10",
        "rank": "Rank",
        "player": "Player",
        "points": "Points",
        "time_short": "Time",
        "percent": "%",
        "leaderboard_empty": "No scores yet. Complete a round to get on the leaderboard.",
        "gif_placeholder": "Your end-of-game GIF will go here",
    },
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
    return render_template(
        "info.html",
        heading="About me" if english else "Despre mine",
        message="A little corner for my geography projects."
        if english
        else "Un mic loc pentru proiectele mele de geografie.",
    )


@app.route("/leaderboard")
def leaderboard():
    english = session.get("language", "ro") == "en"
    return render_template(
        "info.html",
        heading="Leaderboard" if english else "Clasament",
        message="The best quiz scores." if english else "Cele mai bune scoruri la quiz.",
        leaderboard=load_leaderboard(),
    )


@app.route("/contact")
def contact():
    english = session.get("language", "ro") == "en"
    return render_template(
        "info.html",
        heading="Contact",
        message="You can reach me at boiciuc.roxana@gmail.com."
        if english
        else "Îmi poți scrie la boiciuc.roxana@gmail.com.",
    )


@app.route("/quiz", methods=["GET", "POST"])
def quiz():
    # Start a new round when no player name is in the session.
    if "player_name" not in session:
        if request.method == "POST":
            player_name = request.form.get("player_name", "").strip()[:32]

            if player_name:
                county_order = list(range(len(counties_data)))
                random.shuffle(county_order)

                session["player_name"] = player_name
                session["county_order"] = county_order
                session["current_question"] = 0
                session["score"] = 0
                session["wrong_answers"] = []
                session["started_at"] = time.time()
                session["result_saved"] = False

                return redirect(url_for("quiz"))

        return render_template("index.html", screen="start")

    player_name = session["player_name"]
    county_order = session["county_order"]
    current_question = session["current_question"]

    if current_question >= len(county_order):
        elapsed_seconds = max(
            0,
            int(time.time() - session.get("started_at", time.time())),
        )

        if not session.get("result_saved"):
            session["result_id"] = save_score(
                player_name,
                session["score"],
                len(county_order),
                elapsed_seconds,
            )
            session["result_saved"] = True

        return render_template(
            "index.html",
            screen="finished",
            player_name=player_name,
            score=session["score"],
            total=len(county_order),
            elapsed_seconds=elapsed_seconds,
            result_id=session.get("result_id"),
            wrong_answers=session["wrong_answers"],
            leaderboard=load_leaderboard(),
        )

    county_index = county_order[current_question]
    current_county = counties_data[county_index]

    if request.method == "POST":
        user_answer = request.form.get("answer", "").strip()
        correct_answer = current_county["capital"]
        passed = request.form.get("action") == "pass"

        if not passed and normalize_text(user_answer) == normalize_text(correct_answer):
            session["score"] += 1
        else:
            wrong_answers = session["wrong_answers"]
            wrong_answers.append(
                {
                    "county": current_county["county"],
                    "user_answer": user_answer,
                    "correct_answer": correct_answer,
                    "passed": passed,
                }
            )
            session["wrong_answers"] = wrong_answers

        session["current_question"] += 1
        return redirect(url_for("quiz"))

    capital = current_county["capital"]
    hint = (
        f"{TRANSLATIONS.get(session.get('language', 'ro'), TRANSLATIONS['ro'])['hint_starts']} "
        f"“{capital[0]}” · {len(capital.split())} "
        f"{TRANSLATIONS.get(session.get('language', 'ro'), TRANSLATIONS['ro'])['hint_words']}"
    )

    return render_template(
        "index.html",
        screen="game",
        player_name=player_name,
        county=current_county["county"],
        question_number=current_question + 1,
        total=len(county_order),
        score=session["score"],
        hint=hint,
        started_at=session.get("started_at", time.time()),
    )


@app.route("/restart", methods=["POST"])
def restart():
    session.clear()
    return redirect(url_for("quiz"))


if __name__ == "__main__":
    app.run(debug=True)
