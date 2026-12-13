#import web elements from WTF
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Length, EqualTo, Regexp


#create a class for the web elements needed for a Login Form
class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')


#create a class for the web elements needed for a Register Form
class RegisterForm(FlaskForm):
    username = StringField('Username', validators=[
        DataRequired(),
        Length(min=3, max=30, message='Username must be 3-30 characters.'),
        Regexp(r'^[A-Za-z0-9._]+$', message='Username can only use letters, numbers, dots and underscores.')])
    email = StringField('Email', validators=[
        DataRequired(),
        Length(max=50, message='Email must be 50 characters or less.'),
        Regexp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', message='Please enter a valid email address.')])
    password = PasswordField('Password', validators=[
        DataRequired(),
        Length(min=8, message='Password must be at least 8 characters.')])
    confirm = PasswordField('Confirm Password', validators=[
        DataRequired(),
        EqualTo('password', message='The two passwords do not match.')])
    submit = SubmitField('Register')
