#import packages to allow a connection to postgreSQL database
import psycopg2
#import os to find the schema.sql file in the project folder
import os
#import Config to get the database login details
from config import Config

#connect to the default postgres database so we can create our own database
conn = psycopg2.connect(database="postgres", user=Config.DB_USER, password=Config.DB_PASSWORD,
                        host=Config.DB_HOST, port=Config.DB_PORT)

#create database cannot run inside a transaction so we turn on autocommit
conn.autocommit = True

#create a cursor/pointer
cur = conn.cursor()

#check if our database already exists
cur.execute("select 1 from pg_database where datname = %s;", (Config.DB_NAME,))

#create the database if it does not exist yet
#(a database name cannot be passed as a parameter, the name comes from config.py not from a user)
if cur.fetchone() is None:
    cur.execute("create database " + Config.DB_NAME + ";")
    print("Database " + Config.DB_NAME + " created.")
else:
    print("Database " + Config.DB_NAME + " already exists.")

#close the cursor and the connection to the postgres database
cur.close()
conn.close()

#connect to our new database
conn = psycopg2.connect(database=Config.DB_NAME, user=Config.DB_USER, password=Config.DB_PASSWORD,
                        host=Config.DB_HOST, port=Config.DB_PORT)
cur = conn.cursor()

#store the path of the sql file in a variable
path = os.path.dirname(os.path.abspath(__file__))
sql_file = os.path.join(path, 'schema.sql')

#open the sql file and run the sql code to create the tables
with open(sql_file) as sqlfile:
    cur.execute(sqlfile.read())

#commit the sql code to the database
conn.commit()

#check the tables now exist in the database
cur.execute("select table_name from information_schema.tables where table_schema='public' order by table_name;")
tables = cur.fetchall()
print("Tables created: " + ", ".join(row[0] for row in tables))

#close the cursor object in the database
cur.close()
#close the database connection
conn.close()
