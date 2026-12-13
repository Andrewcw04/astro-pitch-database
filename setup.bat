@echo off
REM one-step setup for Astro Pitch Database on Windows:  setup.bat
REM creates the virtual environment, installs the packages and builds the database

REM create the virtual environment if it does not exist yet
if not exist .venv python -m venv .venv

REM activate the virtual environment
call .venv\Scripts\activate

REM install the packages listed in requirements.txt
python -m pip install --upgrade pip
pip install -r requirements.txt

REM create the .env settings file the first time, then stop so the password can be set
if not exist .env (
    copy .env.example .env
    echo Created .env - set DB_PASSWORD for your PostgreSQL, then run setup.bat again.
    exit /b 0
)

REM create the database and tables, then insert the data
python initialise_db.py
python populate_db.py

echo Setup complete. Start the web service with:  flask --app astropitch run
