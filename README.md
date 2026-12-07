# GeoQuiz

A Python learning project: an interactive geography quiz about Romania.

## Features

- Prompts for a player name and asks one randomly ordered question for each county.
- Lets players pass on a question and reveal a hidden hint with the capital’s first letter and word count.
- Tracks the round time and score.
- Saves completed rounds to a SQLite leaderboard, ranked by points and then fastest time; scores show both points and percentage.
- Stores each completed run separately, so identical player names never overwrite or merge scores.
- Shows the top ten scores on the leaderboard page and beside the finished game.
- Supports Romanian and English, plus dark and light themes.
- Includes a placeholder for a future end-of-game GIF.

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
