# Astro Pitch Database

> **Status: complete** – final project submission for INFO8021 DevOps Strategy and Automation (December 2026).
> No new features are planned; only fixes from the technical debt list will be added.

## What the project does

**Astro Pitch Database** is a Flask web service that helps people in Cork find an astro pitch that suits them.

| # | Feature | Page |
|---|---------|------|
| – | Basic web service: Home and About Us pages | `/`, `/about` |
| 1 | Search pitches by opening time | `/search/opening-time` |
| 2 | Filter pitches by group size or pitch size | `/search/group-size` |
| 3 | Register an account (passwords are **hashed**) | `/register` |
| 4 | Login and logout | `/login`, `/logout` |

## Why the project is useful

Players often only know _when_ they want to play and _how many_ people are coming.
This web service answers both questions in one place: which pitches are open at that time,
and which pitch size fits the group, smallest first, so groups do not book a full-size pitch they do not need.

## Who the project is for

Casual players, five-a-side teams, schools and community groups who book astro pitches.

## Most recent update

All four features have been merged into `main` from their own side branches
(`feature/search-by-opening-time`, `feature/filter-by-group-size`, `feature/register`, `feature/login`).
The side branches have not been deleted, for marking purposes.

## Requirements

* Python 3.12 or newer
* PostgreSQL (with pgAdmin 4 to view the tables)
* The Python packages in `requirements.txt` (Flask, Flask-WTF, psycopg2-binary, pytest, gunicorn ...)

## Getting started

**1. Download the code**

```
git clone https://github.com/Andrewcw04/astro-pitch-database.git
cd astro-pitch-database
```

**2. Run the setup script** – it creates the `.venv` virtual environment, installs the packages,
creates the database and tables, and inserts the data.

```
./setup.sh        (macOS / Linux)
setup.bat         (Windows)
```

The first run creates a `.env` file. Open it, set `DB_PASSWORD` (and `DB_PORT` if your PostgreSQL
does not use 5432) and run the script again.

**3. Start the web service**

>source .venv/bin/activate  
flask --app astropitch run

On Windows use `.venv\Scripts\activate` and then `flask --app astropitch run`.
Open <http://127.0.0.1:5000> in a browser. The seed users (for example `ciaran_m`) sign in with the
`DEMO_PASSWORD` from `.env`.

**Manual setup** (instead of the script):

```
python -m venv .venv
.venv\Scripts\activate            (Windows)   or   source .venv/bin/activate   (macOS)
pip install -r requirements.txt
python initialise_db.py
python populate_db.py
```

## Running the tests

The tests are in the `tests` folder. `conftest.py` creates a test app, a test browser and a
**mock database**, so the tests do not need PostgreSQL to be running.

```
python -m pytest -v
```

`tests/test_routes.py` has a test method for every route: the basic pages and each of the four features.

## Pipeline

`.github/workflows/ci.yml` runs on GitHub Actions every time code is pushed to `main` or a feature branch.
It installs Python 3.12 and the packages in `requirements.txt`, then runs `pytest`.
A green tick on the **Actions** tab means all tests passed.

## Docker

The `Dockerfile` builds a production image that runs the web service with **gunicorn**.
`docker-compose.yml` runs the web service and PostgreSQL together.

```
docker compose up -d --build
docker compose exec web python initialise_db.py
docker compose exec web python populate_db.py
```

Then open <http://localhost:8000>.

## Project structure

```
astro-pitch-database/
    .github/workflows/ci.yml    pipeline
    app/
        __init__.py             creates the Flask app
        routes.py               db_connect() and every route
        forms.py                LoginForm and RegisterForm (Flask-WTF)
        static/style.css
        templates/              base, index, about, search_time, filter_size, register, login
    data/                       facility.csv, pitch.csv, users.csv, review.csv
    tests/                      conftest.py, test_routes.py
    astropitch.py               start file for the web service
    config.py                   settings (read from .env)
    schema.sql                  sql code to create the tables
    initialise_db.py            creates the database and tables
    populate_db.py              inserts the data (passwords hashed)
    setup.sh / setup.bat        one-step setup
    requirements.txt
    Dockerfile
    docker-compose.yml
```

## Getting help

Please open an issue on the GitHub repository:
<https://github.com/Andrewcw04/astro-pitch-database/issues>

## Who maintains the project

**Andrew White** (R00253860), Munster Technological University – BIS Year 4.
