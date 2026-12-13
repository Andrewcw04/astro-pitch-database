#import os to allow for interaction with environment variables in the operating system
import os
#import load_dotenv to read the settings saved in the .env file
from dotenv import load_dotenv

#load the settings from the .env file into the environment variables
load_dotenv()

#create class to hold config data for web service
class Config:
    #define secret key used to sign the session cookie and protect the web forms (CSRF)
    SECRET_KEY = os.environ.get('SECRET_KEY') or "dev-only-change-me"

    #define the login details for the postgreSQL database
    DB_NAME = os.environ.get('DB_NAME') or "astropitch"
    DB_USER = os.environ.get('DB_USER') or "postgres"
    DB_PASSWORD = os.environ.get('DB_PASSWORD') or "postgres"
    DB_HOST = os.environ.get('DB_HOST') or "localhost"
    DB_PORT = os.environ.get('DB_PORT') or "5432"
