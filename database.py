# database helper (simple wrapper around sqlite3 if needed in future)
import sqlite3, os
DB = os.path.join(os.path.dirname(__file__), "chess.db")

def get_conn():
    conn = sqlite3.connect(DB)
    return conn
