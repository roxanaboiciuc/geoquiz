# GeoQuiz

A Python learning project: an interactive geography quiz about Romania.

## Features

- Offers county-seat municipality questions, reverse county questions, and a Europe capitals quiz with two answer choices per question.
- Lets players pass in all games; county quizzes also have a hidden first-letter and word-count hint.
- Tracks the round time and score.
- Saves completed rounds by game mode to a SQLite leaderboard, ranked by points and then fastest time; scores show both points and percentage.
- Stores each completed run separately, so identical player names never overwrite or merge scores.
- Shows each mode’s top ten scores on the leaderboard page and beside the finished game.
- Supports Romanian and English, plus dark and light themes.
- Provides a feedback form on the Contact page and after each game; it opens a prefilled email draft without collecting or storing an email address.
- Lists a feedback form on the Contact page and after each game; it opens a prefilled email draft without collecting or storing an email address.

## Run locally

Install the packages from `requirements.txt`, then run:

```bash
python main.py
```

By default, the SQLite database is created at `instance/leaderboard.sqlite3`.

## Keep leaderboard data on Render

The leaderboard uses SQLite. Render’s local filesystem is not persistent across service replacement unless a persistent disk is attached. To keep scores between deploys:

1. Attach a Render persistent disk mounted at `/var/data`.
2. Set the service environment variable `DATABASE_PATH=/var/data/leaderboard.sqlite3`.

Without a persistent disk, the app still records and displays scores, but they may be lost when the service restarts or is redeployed.

Set a private `SECRET_KEY` environment variable in production as well.

## Deployment

The app is published at <https://geoquiz-fmp0.onrender.com/>.
