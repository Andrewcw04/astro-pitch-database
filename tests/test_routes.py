#import necessary packages for testing purposes
import pytest
from werkzeug.security import generate_password_hash, check_password_hash


#test method for the index page
def test_index_page(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b"Welcome to Astro Pitch Database" in response.data


#test method for the /index link to the index page
def test_index_link(client):
    response = client.get('/index')
    assert response.status_code == 200


#test method for the about page
def test_about_page(client):
    response = client.get('/about')
    assert response.status_code == 200
    assert b"About Us" in response.data


#test method to check an unknown page returns a 404 error
def test_unknown_page(client):
    response = client.get('/does-not-exist')
    assert response.status_code == 404


#example rows returned by the database for the pitch search tests
PITCH_ROW = ('P006', 'Mahon Pitch 1', '5-a-side', 10, '06:30', '23:00',
             'Mahon Astro Centre', 'Skehard Road, Mahon, Cork', '4.5', 2)


#test method for loading the search by opening time page (Feature 1)
def test_search_time_page_loads(client):
    response = client.get('/search/opening-time')
    assert response.status_code == 200
    assert b"Search Pitches by Opening Time" in response.data


#test method for checking the search returns the open pitches
def test_search_time_results(client, mock_db):
    #simulate the database returning one open pitch
    mock_db.fetchall.return_value = [PITCH_ROW]

    response = client.get('/search/opening-time?start=17:00&end=21:30')

    assert response.status_code == 200
    assert b"Mahon Pitch 1" in response.data
    assert b"1 pitch open" in response.data
    #check the times were passed to the sql code as parameters
    sql, params = mock_db.execute.call_args[0]
    assert params == ('17:00', '21:30')


#test method to check the page can handle no pitches being open
def test_search_time_no_results(client, mock_db):
    mock_db.fetchall.return_value = []
    response = client.get('/search/opening-time?start=05:00')
    assert response.status_code == 200
    assert b"No pitches are open" in response.data


#test method to check the page rejects a time in the wrong format
def test_search_time_invalid_time(client, mock_db):
    response = client.get('/search/opening-time?start=25:99')
    assert response.status_code == 200
    assert b"HH:MM format" in response.data
    #the database should not be used when the input is invalid
    mock_db.execute.assert_not_called()


#test method to check the finish time must be after the start time
def test_search_time_end_before_start(client, mock_db):
    response = client.get('/search/opening-time?start=20:00&end=19:00')
    assert response.status_code == 200
    assert b"finish time must be after the start time" in response.data


#example rows returned by the database for the group size tests (smallest first)
SIZE_ROWS = [('P008', 'Mahon Pitch 3', '7-a-side', 14, 2, '08:00', '22:00', 'Mahon Astro Centre', 'Skehard Road'),
             ('P012', 'Blackpool 9s Pitch', '9-a-side', 18, 6, '17:00', '22:00', 'Blackpool Leisure Pitches', 'Commons Road')]


#test method for loading the group size page (Feature 2)
def test_group_size_page_loads(client):
    response = client.get('/search/group-size')
    assert response.status_code == 200
    assert b"Find a Pitch for Your Group" in response.data


#test method for checking the filter returns pitches big enough, smallest first
def test_group_size_results(client, mock_db):
    mock_db.fetchall.return_value = SIZE_ROWS

    response = client.get('/search/group-size?players=12&size=')

    assert response.status_code == 200
    assert b"Mahon Pitch 3" in response.data
    assert b"2 pitches found" in response.data
    #the smallest pitch that fits the group is suggested
    assert b"<strong>7-a-side</strong>" in response.data
    sql, params = mock_db.execute.call_args[0]
    assert params == (12, 12, None, None)


#test method for filtering by pitch size only
def test_group_size_pitch_size_only(client, mock_db):
    mock_db.fetchall.return_value = []
    response = client.get('/search/group-size?players=&size=11-a-side')
    assert response.status_code == 200
    sql, params = mock_db.execute.call_args[0]
    assert params == (1, 1, '11-a-side', '11-a-side')


#test method to check a group that is too large is rejected
def test_group_size_too_large(client, mock_db):
    response = client.get('/search/group-size?players=80&size=')
    assert b"whole number from 1 to 50" in response.data
    mock_db.execute.assert_not_called()


#test method to check a group size that is not a number is rejected
def test_group_size_not_a_number(client, mock_db):
    response = client.get('/search/group-size?players=ten&size=')
    assert b"whole number from 1 to 50" in response.data


#test method to check an unknown pitch size is rejected
def test_group_size_unknown_pitch_size(client, mock_db):
    response = client.get('/search/group-size?players=&size=3-a-side')
    assert b"choose a pitch size from the list" in response.data
    mock_db.execute.assert_not_called()


#details for a new user used by the register tests
NEW_USER = {"username": "jane_doe", "email": "jane@example.com",
            "password": "secretpassword", "confirm": "secretpassword"}


#test method for loading the register page (Feature 3)
def test_register_page_loads(client):
    response = client.get("/register")
    assert response.status_code == 200
    assert b"Register" in response.data


#test method for checking a new user is saved with a hashed password
def test_register_success(client, mock_db):
    #simulate the database: username and email are free, the next user number is 21
    mock_db.fetchall.return_value = []
    mock_db.fetchone.return_value = (21,)

    response = client.post("/register", data=NEW_USER, follow_redirects=True)

    assert response.status_code == 200
    assert b"Account created for jane_doe. Please sign in." in response.data
    #find the insert sql code and check the password was hashed before saving
    sql, params = mock_db.execute.call_args[0]
    assert "insert into users" in sql
    assert params[0] == "U021"
    assert params[3] != "secretpassword"
    assert check_password_hash(params[3], "secretpassword")


#test method to check the app can handle a username that is already taken
def test_register_username_taken(client, mock_db):
    mock_db.fetchall.return_value = [("jane_doe", "other@example.com")]
    response = client.post("/register", data=NEW_USER, follow_redirects=True)
    assert b"That username is already taken." in response.data


#test method to check the app can handle an email that is already used
def test_register_email_taken(client, mock_db):
    mock_db.fetchall.return_value = [("someone_else", "jane@example.com")]
    response = client.post("/register", data=NEW_USER, follow_redirects=True)
    assert b"An account with that email already exists." in response.data


#test method to check the two passwords must match
def test_register_passwords_do_not_match(client, mock_db):
    data = dict(NEW_USER, confirm="differentpassword")
    response = client.post("/register", data=data)
    assert b"The two passwords do not match." in response.data
    mock_db.execute.assert_not_called()


#test method to check a short password is rejected
def test_register_short_password(client, mock_db):
    data = dict(NEW_USER, password="short", confirm="short")
    response = client.post("/register", data=data)
    assert b"Password must be at least 8 characters." in response.data
    mock_db.execute.assert_not_called()


#test method to check an invalid email is rejected
def test_register_invalid_email(client, mock_db):
    data = dict(NEW_USER, email="not-an-email")
    response = client.post("/register", data=data)
    assert b"Please enter a valid email address." in response.data


#test method for loading the login page (Feature 4)
def test_login_page_loads(client):
    response = client.get("/login")
    assert response.status_code == 200
    assert b"Sign In" in response.data


#test method for checking if login feature works
def test_login_success(client, mock_db):
    #simulate database returning the user id and a hashed password for user 'jane_doe'
    hashed_pw = generate_password_hash("secretpassword")
    mock_db.fetchone.return_value = ("U021", hashed_pw)

    response = client.post("/login", data={"username": "jane_doe", "password": "secretpassword"}, follow_redirects=True)

    assert response.status_code == 200
    assert b"Logged in successfully!" in response.data
    with client.session_transaction() as test_session:
        assert test_session["user_id"] == "U021"
        assert test_session["username"] == "jane_doe"


#test method to check the app can handle an incorrect password for login
def test_login_invalid_password(client, mock_db):
    hashed_pw = generate_password_hash("secretpassword")
    mock_db.fetchone.return_value = ("U021", hashed_pw)

    response = client.post("/login", data={"username": "jane_doe", "password": "wrongpassword"}, follow_redirects=True)

    assert response.status_code == 200
    assert b"Invalid username or password." in response.data
    with client.session_transaction() as test_session:
        assert "user_id" not in test_session


#test method to check the app can handle an unknown user for login
def test_login_unknown_user(client, mock_db):
    mock_db.fetchone.return_value = None

    response = client.post("/login", data={"username": "nouser", "password": "secretpassword"}, follow_redirects=True)
    assert response.status_code == 200
    assert b"Invalid username or password." in response.data


#test method to check the login form needs both fields filled in
def test_login_empty_form(client, mock_db):
    response = client.post("/login", data={"username": "", "password": ""})
    assert response.status_code == 200
    mock_db.execute.assert_not_called()


#test method for logout feature
def test_logout(client):
    with client.session_transaction() as test_session:
        test_session["user_id"] = "U021"

    response = client.get("/logout", follow_redirects=True)

    assert response.status_code == 200
    assert b"You have been logged out." in response.data
    with client.session_transaction() as test_session:
        assert "user_id" not in test_session
