#!/usr/bin/env bash
#one-step setup for Astro Pitch Database on macOS / Linux:  ./setup.sh
#creates the virtual environment, installs the packages and builds the database
set -e

#move into the project folder
cd "$(dirname "$0")"

#create the virtual environment if it does not exist yet
if [ ! -d .venv ]; then
  python3 -m venv .venv
fi

#activate the virtual environment
source .venv/bin/activate

#install the packages listed in requirements.txt
python -m pip install --upgrade pip
pip install -r requirements.txt

#create the .env settings file the first time, then stop so the password can be set
if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env - set DB_PASSWORD (and DB_PORT) for your PostgreSQL, then run ./setup.sh again."
  exit 0
fi

#create the database and tables, then insert the data
python initialise_db.py
python populate_db.py

echo "Setup complete. Start the web service with:  flask --app astropitch run"
