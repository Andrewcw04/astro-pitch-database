#import render_template, redirect, request, session and flash functions from flask
from flask import render_template, redirect, url_for, request, session, flash
#import app variable from app package
from app import app
#import LoginForm and RegisterForm classes from our forms.py file
from app.forms import LoginForm, RegisterForm
#import psycopg2 to connect to database
import psycopg2
#import datetime to check the format of times typed in by the user
from datetime import datetime
#import security to hash passwords and compare them during user login
from werkzeug.security import generate_password_hash, check_password_hash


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


#pitch sizes the user can choose from and the largest group size allowed
PITCH_SIZES = ['5-a-side', '7-a-side', '9-a-side', '11-a-side']
MAX_GROUP = 50

#column names returned by the group size query
SIZE_COLUMNS = ['pitch_id', 'pitch_name', 'pitch_size', 'max_players', 'spare_places',
                'opens', 'closes', 'facility_name', 'address']


#create an association for the URL /search/group-size
@app.route('/search/group-size')

#Feature 2: create the page to find pitches big enough for a group, smallest pitch first
def filter_by_size():
    #receive the group size and pitch size from the search form
    players = request.args.get('players', '').strip()
    size = request.args.get('size', '').strip()

    #None means no search has been run yet, an empty list means nothing was found
    pitches = None
    best_size = None

    #only search once the form has been submitted
    if 'players' in request.args or size:
        #check the group size is a whole number in the allowed range
        group = None
        valid = True
        if players:
            if players.isdigit() and 1 <= int(players) <= MAX_GROUP:
                group = int(players)
            else:
                flash("Group size must be a whole number from 1 to " + str(MAX_GROUP) + ".")
                valid = False

        #check the pitch size is one from the list
        if valid and size and size not in PITCH_SIZES:
            flash("Please choose a pitch size from the list.")
            valid = False

        if valid and group is None and not size:
            flash("Enter a group size, choose a pitch size, or both.")
            valid = False

        if valid:
            #a group of 1 fits any pitch when only a pitch size is chosen
            need = group or 1
            try:
                #connect to the database and create a cursor obj
                conn = db_connect()
                cur = conn.cursor()

                #sql code to find pitches with enough places, smallest first
                sql = """select p.pitch_id, p.pitch_name, p.pitch_size, p.max_players,
                                p.max_players - %s,
                                to_char(p.opening_time, 'HH24:MI'), to_char(p.closing_time, 'HH24:MI'),
                                f.facility_name, f.address
                         from pitch p
                         join facility f on f.facility_id = p.facility_id
                         where p.max_players >= %s
                           and (%s::varchar is null or p.pitch_size = %s::varchar)
                         order by p.max_players, f.facility_name, p.pitch_name;"""

                #run the sql in our db (values passed as parameters to prevent sql injection)
                cur.execute(sql, (need, need, size or None, size or None))

                #retrieve the results
                rows = cur.fetchall()

                #close db elements
                cur.close()
                conn.close()

                #turn each row into a dictionary so the html page can use the column names
                pitches = [dict(zip(SIZE_COLUMNS, row)) for row in rows]

                #the first pitch is the smallest size that fits the group
                if pitches and group:
                    best_size = pitches[0]['pitch_size']
            except psycopg2.Error:
                flash("Sorry, the pitch database is not available right now.")

    return render_template('filter_size.html', title='Filter by Group Size', pitches=pitches,
                           players=players, size=size, sizes=PITCH_SIZES,
                           best_size=best_size, max_group=MAX_GROUP)


#create an association for the URL /register
@app.route('/register', methods=['GET', 'POST'])

#Feature 3: create the register page to display the web form for a new user
def register():
    #create an instance of a registerform obj and store in a variable called form
    form = RegisterForm()

    #receive valid data from the register.html
    if form.validate_on_submit():

        #create variables to hold user data provided in register.html
        username = form.username.data.strip()
        email = form.email.data.strip().lower()
        password = form.password.data

        try:
            #connect to the database and create a cursor obj
            conn = db_connect()
            cur = conn.cursor()

            #sql code to check if the username or email is already used
            sql = "select username, email from users where lower(username) = lower(%s) or lower(email) = lower(%s);"
            cur.execute(sql, (username, email))
            existing = cur.fetchall()

            if existing:
                #tell the user which details are already taken
                for row in existing:
                    if row[0].lower() == username.lower():
                        flash("That username is already taken.")
                    if row[1].lower() == email:
                        flash("An account with that email already exists.")
            else:
                #sql code to create the next user id (U001, U002 ...)
                sql = "select coalesce(max(cast(substring(user_id from 2) as int)), 0) + 1 from users where user_id ~ '^U[0-9]+$';"
                cur.execute(sql)
                user_id = "U" + str(cur.fetchone()[0]).zfill(3)

                #sql code to insert the new user, the password is hashed before it is saved
                sql = "insert into users(user_id, username, email, password) values(%s, %s, %s, %s);"
                cur.execute(sql, (user_id, username, email, generate_password_hash(password)))

                #commit the sql code to the database
                conn.commit()

                #close db elements
                cur.close()
                conn.close()

                flash("Account created for " + username + ". Please sign in.")
                return redirect(url_for('login'))

            #close db elements
            cur.close()
            conn.close()
        except psycopg2.Error:
            flash("Sorry, we could not create your account right now.")

    return render_template('register.html', title='Register', form=form)


#create an association for the URL /login
@app.route('/login', methods=['GET', 'POST'])

#Feature 4: create the login page to display web form for user
def login():
    #create an instance of a loginform obj and store in a variable called form
    form = LoginForm()

    #receive valid data from the login.html
    if form.validate_on_submit():

        #create variables to hold user data provided in login.html
        username = form.username.data.strip()
        password = form.password.data

        try:
            #connect to the database and create a cursor obj
            conn = db_connect()
            cur = conn.cursor()

            #sql code to retrieve the user id and hashed password for provided username
            sql = "select user_id, password from users where lower(username) = lower(%s);"

            #run the sql in our db
            cur.execute(sql, (username,))

            #retrieve the results
            user_data = cur.fetchone()

            #close db elements
            cur.close()
            conn.close()

            #check if user_data is valid and if so check password provided is correct
            if user_data and check_password_hash(user_data[1], password):
                #create a session with the user id and username
                session.clear()
                session['user_id'] = user_data[0]
                session['username'] = username
                #keep the user logged in after the browser closes if remember me was ticked
                session.permanent = bool(form.remember_me.data)
                flash("Logged in successfully!")
                return redirect(url_for('index'))
            else:
                flash("Invalid username or password.")
        except psycopg2.Error:
            flash("Sorry, signing in is not available right now.")

    return render_template('login.html', title='Sign In', form=form)


#create an association for the URL /logout
@app.route('/logout')

#Feature 4: clear the session to log the user out
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for('index'))

