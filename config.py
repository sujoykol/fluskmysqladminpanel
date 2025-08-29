import os
import MySQLdb

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")

SECRET_KEY = "secret123"

def get_db():
    return MySQLdb.connect(host="localhost",
                           user="root",
                           passwd="",
                           db="flaskdbnew")
