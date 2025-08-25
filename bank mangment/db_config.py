import mysql.connector

def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",         # change to your MySQL username
        password="Smriti@1234", # change to your MySQL password
        database="bank_db"
    )
    return connection
