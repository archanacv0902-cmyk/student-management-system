import mysql.connector

def get_connection():

    con = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Charlie@1996",
        database="student_management"
    )

    return con