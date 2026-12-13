#import render_template function from flask
from flask import render_template
#import app variable from app package
from app import app
#import psycopg2 to connect to database
import psycopg2


#create the database connection using the login details in config.py
def db_connect():
    return psycopg2.connect(database=app.config['DB_NAME'], user=app.config['DB_USER'],
                            password=app.config['DB_PASSWORD'], host=app.config['DB_HOST'],
                            port=app.config['DB_PORT'])


#create an association for the URL /
@app.route('/')

#create an association for the URL /index
@app.route('/index')

#create the index page to display intro text
def index():
    return render_template('index.html', title='Home')


#create an association for the URL /about
@app.route('/about')

#create the about page to describe the web service
def about():
    return render_template('about.html', title='About Us')
