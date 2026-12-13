#import render_template, request and flash functions from flask
from flask import render_template, request, flash
#import app variable from app package
from app import app
#import psycopg2 to connect to database
import psycopg2
#import datetime to check the format of times typed in by the user
from datetime import datetime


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


#column names returned by the pitch search queries (used to turn each row into a dictionary)
TIME_COLUMNS = ['pitch_id', 'pitch_name', 'pitch_size', 'max_players', 'opens', 'closes',
                'facility_name', 'address', 'avg_rating', 'review_count']


#check a time typed in by the user is in HH:MM format, return None if it is not
def check_time(value):
    try:
        return datetime.strptime(value, '%H:%M').strftime('%H:%M')
    except ValueError:
        return None


#create an association for the URL /search/opening-time
@app.route('/search/opening-time')

#Feature 1: create the search page to show every pitch open at the time the user wants to play
def search_by_time():
    #receive the start and finish times from the search form (blank if not searched yet)
    start = request.args.get('start', '').strip()
    end = request.args.get('end', '').strip()

    #None means no search has been run yet, an empty list means nothing was found
    pitches = None

    if start:
        #check the times are valid before using them in the sql code
        start_time = check_time(start)
        end_time = check_time(end) if end else start_time

        if start_time is None or end_time is None:
            flash("Please enter times in HH:MM format, e.g. 18:30.")
        elif end_time <= start_time and end:
            flash("The finish time must be after the start time.")
        else:
            try:
                #connect to the database and create a cursor obj
                conn = db_connect()
                cur = conn.cursor()

                #sql code to find pitches open from the start time until the finish time,
                #with the facility details and the average review rating
                sql = """select p.pitch_id, p.pitch_name, p.pitch_size, p.max_players,
                                to_char(p.opening_time, 'HH24:MI'), to_char(p.closing_time, 'HH24:MI'),
                                f.facility_name, f.address,
                                to_char(avg(r.rating), 'FM9.0'), count(r.review_id)
                         from pitch p
                         join facility f on f.facility_id = p.facility_id
                         left join review r on r.pitch_id = p.pitch_id
                         where p.opening_time <= %s::time and p.closing_time >= %s::time
                         group by p.pitch_id, f.facility_id
                         order by p.opening_time, f.facility_name, p.pitch_name;"""

                #run the sql in our db (values passed as parameters to prevent sql injection)
                cur.execute(sql, (start_time, end_time))

                #retrieve the results
                rows = cur.fetchall()

                #close db elements
                cur.close()
                conn.close()

                #turn each row into a dictionary so the html page can use the column names
                pitches = [dict(zip(TIME_COLUMNS, row)) for row in rows]
            except psycopg2.Error:
                flash("Sorry, the pitch database is not available right now.")

    return render_template('search_time.html', title='Search by Opening Time',
                           pitches=pitches, start=start, end=end)
