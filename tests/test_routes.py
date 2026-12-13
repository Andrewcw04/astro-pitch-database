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
