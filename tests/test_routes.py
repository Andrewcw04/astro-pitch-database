#import necessary packages for testing purposes
import pytest
from werkzeug.security import generate_password_hash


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
