#import packages to allow to open a csv file and a connection to postgreSQL database
import psycopg2
import csv
import os
#import security to encrypt password before inserting in to table
from werkzeug.security import generate_password_hash
#import Config to get the database login details
from config import Config

#connect to the database
conn = psycopg2.connect(database=Config.DB_NAME, user=Config.DB_USER, password=Config.DB_PASSWORD,
                        host=Config.DB_HOST, port=Config.DB_PORT)

#create a cursor/pointer
cur = conn.cursor()

#store the path of the data folder in a variable
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data') + os.sep

#the seed users all get the same demo password (read from .env), it is hashed before it is saved
demo_password = os.environ.get('DEMO_PASSWORD') or "AstroPitch2026!"

#empty the tables first so the script can be run again
cur.execute("truncate review, users, pitch, facility;")

#open data file and read in data row by row to insert into table facility
csv_file_facility = path + 'facility.csv'
with open(csv_file_facility, newline="") as csvfile:
    dataReader = csv.reader(csvfile, delimiter=',')
    #skip the header row with the column names
    next(dataReader)
    for row in dataReader:
        #create the sql code to insert the values into the table facility
        sql = "insert into facility(facility_id, facility_name, address) values(%s, %s, %s);"
        #execute the sql code (values are passed as parameters to prevent sql injection)
        cur.execute(sql, (row[0], row[1], row[2]))
    #close the csv file
    csvfile.close()

#open data file and read in data row by row to insert into table pitch
csv_file_pitch = path + 'pitch.csv'
with open(csv_file_pitch, newline="") as csvfile:
    dataReader = csv.reader(csvfile, delimiter=',')
    next(dataReader)
    for row in dataReader:
        #create the sql code to insert the values into the table pitch
        sql = ("insert into pitch(pitch_id, pitch_name, pitch_size, max_players, opening_time, closing_time, facility_id) "
               "values(%s, %s, %s, %s, %s, %s, %s);")
        #execute the sql code
        cur.execute(sql, (row[0], row[1], row[2], int(row[3]), row[4], row[5], row[6]))
    csvfile.close()

#hash the demo password once (each hash gets its own random salt)
hashed_password = generate_password_hash(demo_password)

#open data file and read in data row by row to insert into table users
csv_file_users = path + 'users.csv'
with open(csv_file_users, newline="") as csvfile:
    dataReader = csv.reader(csvfile, delimiter=',')
    next(dataReader)
    for row in dataReader:
        #create the sql code to insert the values into the table users with the hashed password
        sql = "insert into users(user_id, username, email, password) values(%s, %s, %s, %s);"
        #execute the sql code
        cur.execute(sql, (row[0], row[1], row[2], hashed_password))
    csvfile.close()

#open data file and read in data row by row to insert into table review
csv_file_review = path + 'review.csv'
with open(csv_file_review, newline="") as csvfile:
    dataReader = csv.reader(csvfile, delimiter=',')
    next(dataReader)
    for row in dataReader:
        #create the sql code to insert the values into the table review
        sql = ("insert into review(review_id, rating, comment, review_date, user_id, pitch_id) "
               "values(%s, %s, %s, %s, %s, %s);")
        #execute the sql code
        cur.execute(sql, (row[0], int(row[1]), row[2], row[3], row[4], row[5]))
    csvfile.close()

#commit the sql code to the database
conn.commit()

#count the rows in each table to check the data was inserted
for table in ["facility", "pitch", "users", "review"]:
    cur.execute("select count(*) from " + table + ";")
    print(table + ": " + str(cur.fetchone()[0]) + " rows")

#close the cursor object in the database
cur.close()
#close the database connection.
conn.close()
