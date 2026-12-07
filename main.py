import json
import os
import random
import sqlite3
import time
import unicodedata
from contextlib import closing
from pathlib import Path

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
GAME_MODES = {"county_to_capital", "capital_to_county"}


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
                game_mode TEXT NOT NULL DEFAULT 'county_to_capital',
                score INTEGER NOT NULL,
                total INTEGER NOT NULL,
                elapsed_seconds INTEGER NOT NULL,
                completed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        columns = {
            row["name"]
            for row in connection.execute("PRAGMA table_info(leaderboard)")
        }
        if "game_mode" not in columns:
            connection.execute(
                "ALTER TABLE leaderboard ADD COLUMN game_mode TEXT NOT NULL "
                "DEFAULT 'county_to_capital'"
            )


def save_score(player_name, game_mode, score, total, elapsed_seconds):
    with closing(get_db_connection()) as connection, connection:
        cursor = connection.execute(
            """
            INSERT INTO leaderboard (
                player_name, game_mode, score, total, elapsed_seconds
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (player_name, game_mode, score, total, elapsed_seconds),
        )
        return cursor.lastrowid


def load_leaderboard(game_mode, limit=10):
    with closing(get_db_connection()) as connection, connection:
        rows = connection.execute(
            """
            SELECT id, player_name, game_mode, score, total,
                   elapsed_seconds, completed_at
            FROM leaderboard
            WHERE game_mode = ?
            ORDER BY score DESC, elapsed_seconds ASC, completed_at ASC, id ASC
            LIMIT ?
            """,
            (game_mode, limit),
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
        "intro_reverse": "Vei primi câte o reședință de județ și va trebui să ghicești județul.",
        "name": "Cum te numești?",
        "name_placeholder": "Exemplu: Roxana",
        "start": "Începe jocul",
        "hello": "Bună,",
        "begin": "Hai să începem.",
        "question": "Întrebarea",
        "of": "din",
        "score": "Scor:",
        "ask": "Care este reședința județului",
        "ask_county": "Cărui județ îi aparține reședința",
        "answer": "Răspunsul tău:",
        "answer_placeholder": "Scrie reședința",
        "answer_county_placeholder": "Scrie numele județului",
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
        "game_county_to_capital": "Județ → Reședință",
        "game_capital_to_county": "Reședință → Județ",
        "more_games": "Mai multe jocuri, în curând",
        "guess_flag": "Ghicește steagul",
        "europe_map": "Harta Europei (hartă mută)",
        "coming_soon": "În curând",
        "feedback_title": "Trimite feedback",
        "feedback_after_game": "Ai o sugestie despre joc?",
        "feedback_prompt": "Spune-mi ce ți-a plăcut sau ce am putea îmbunătăți.",
        "feedback_placeholder": "Scrie feedback-ul aici…",
        "feedback_send": "Trimite feedback",
        "feedback_notice": "Se va deschide aplicația ta de e-mail cu mesajul pregătit. Feedback-ul nu este salvat pe site.",
        "feedback_subject": "Despre Geo Quiz",
        "feedback_opened": "Mesajul este pregătit în aplicația ta de e-mail.",
        "contact_intro": "Trimite-mi feedback despre GeoQuiz.",
        "contact_link": "Contactează-mă",
    },
    "en": {
        "title": "Romania GeoQuiz",
        "start_title": "Test your knowledge of Romania",
        "intro": "You’ll get one question for every county, with one attempt per answer.",
        "intro_reverse": "You’ll be given each county-seat municipality and asked to name its county.",
        "name": "What is your name?",
        "name_placeholder": "For example: Roxana",
        "start": "Start the quiz",
        "hello": "Hi,",
        "begin": "Let’s get started.",
        "question": "Question",
        "of": "of",
        "score": "Score:",
        "ask": "What is the county-seat municipality of",
        "ask_county": "Which county has this county-seat municipality",
        "answer": "Your answer:",
        "answer_placeholder": "Type the county-seat municipality",
        "answer_county_placeholder": "Type the county name",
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
        "game_county_to_capital": "County → County seat",
        "game_capital_to_county": "County seat → County",
        "more_games": "More games coming soon",
        "guess_flag": "Guess the Flag Game",
        "europe_map": "Europe Map (silent map)",
        "coming_soon": "Coming soon",
        "feedback_title": "Send feedback",
        "feedback_after_game": "Have a suggestion about the game?",
        "feedback_prompt": "Tell me what you liked or what we could improve.",
        "feedback_placeholder": "Write your feedback here…",
        "feedback_send": "Send feedback",
        "feedback_notice": "This opens a prepared email in your mail app. The site does not store your feedback.",
        "feedback_subject": "About the Geo Quiz",
        "feedback_opened": "Your message is ready in your mail app.",
        "contact_intro": "Send me feedback about GeoQuiz.",
        "contact_link": "Contact me",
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
    game_mode = request.args.get("mode", "county_to_capital")
    if game_mode not in GAME_MODES:
        game_mode = "county_to_capital"
    return render_template(
        "info.html",
        heading="Leaderboard" if english else "Clasament",
        message="The best quiz scores." if english else "Cele mai bune scoruri la quiz.",
        leaderboard=load_leaderboard(game_mode),
        game_mode=game_mode,
    )


@app.route("/contact")
def contact():
    english = session.get("language", "ro") == "en"
    return render_template(
        "info.html",
        heading="Contact",
        message="Send me feedback about GeoQuiz."
        if english
        else "Trimite-mi feedback despre GeoQuiz.",
    )


@app.route("/quiz", methods=["GET", "POST"])
def quiz():
    # The mode in a game session cannot be changed by later form submissions.
    if "player_name" not in session:
        game_mode = request.values.get(
            "mode",
            session.get("pending_game_mode", "county_to_capital"),
        )
        if game_mode not in GAME_MODES:
            game_mode = "county_to_capital"
        session["pending_game_mode"] = game_mode

        if request.method == "POST":
            game_mode = request.form.get("game_mode", game_mode)
            if game_mode not in GAME_MODES:
                game_mode = "county_to_capital"
            player_name = request.form.get("player_name", "").strip()[:32]

            if player_name:
                county_order = list(range(len(counties_data)))
                random.shuffle(county_order)

                session["player_name"] = player_name
                session.pop("pending_game_mode", None)
                session["game_mode"] = game_mode
                session["county_order"] = county_order
                session["current_question"] = 0
                session["score"] = 0
                session["wrong_answers"] = []
                session["started_at"] = time.time()
                session["result_saved"] = False
                session.pop("result_id", None)

                return redirect(url_for("quiz", mode=game_mode))

        language = session.get("language", "ro")
        translations = TRANSLATIONS.get(language, TRANSLATIONS["ro"])
        intro = (
            translations["intro"]
            if game_mode == "county_to_capital"
            else translations["intro_reverse"]
        )
        return render_template(
            "index.html",
            screen="start",
            game_mode=game_mode,
            intro=intro,
        )

    player_name = session["player_name"]
    game_mode = session.get("game_mode", "county_to_capital")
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
                game_mode,
                session["score"],
                len(county_order),
                elapsed_seconds,
            )
            session["result_saved"] = True

        return render_template(
            "index.html",
            screen="finished",
            player_name=player_name,
            game_mode=game_mode,
            score=session["score"],
            total=len(county_order),
            elapsed_seconds=elapsed_seconds,
            result_id=session.get("result_id"),
            wrong_answers=session["wrong_answers"],
            leaderboard=load_leaderboard(game_mode),
        )

    county_index = county_order[current_question]
    current_county = counties_data[county_index]
    language = session.get("language", "ro")
    translations = TRANSLATIONS.get(language, TRANSLATIONS["ro"])

    if game_mode == "county_to_capital":
        prompt = translations["ask"]
        question_clue = current_county["county"]
        correct_answer = current_county["capital"]
        answer_placeholder = translations["answer_placeholder"]
    else:
        prompt = translations["ask_county"]
        question_clue = current_county["capital"]
        correct_answer = current_county["county"]
        answer_placeholder = translations["answer_county_placeholder"]

    if request.method == "POST":
        user_answer = request.form.get("answer", "").strip()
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

    hint = (
        f"{translations['hint_starts']} “{correct_answer[0]}” · "
        f"{len(correct_answer.split())} {translations['hint_words']}"
    )

    return render_template(
        "index.html",
        screen="game",
        player_name=player_name,
        game_mode=game_mode,
        county=current_county["county"],
        prompt=prompt,
        question_clue=question_clue,
        answer_placeholder=answer_placeholder,
        question_number=current_question + 1,
        total=len(county_order),
        score=session["score"],
        hint=hint,
        started_at=session.get("started_at", time.time()),
    )


@app.route("/restart", methods=["POST"])
def restart():
    game_mode = request.form.get("game_mode", "county_to_capital")
    if game_mode not in GAME_MODES:
        game_mode = "county_to_capital"
    session.clear()
    return redirect(url_for("quiz", mode=game_mode))


if __name__ == "__main__":
    app.run(debug=True)
