# bot/db.py
import sqlite3
from contextlib import contextmanager

DB_PATH = "engajamento.db"

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA journal_mode=WAL;")
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS memoria_arrobas (
                numero TEXT PRIMARY KEY,
                arroba TEXT,
                status TEXT,
                data_registro TEXT
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS status_membros (
                arroba TEXT,
                numero TEXT,
                estado TEXT,
                data_registro TEXT,
                PRIMARY KEY (arroba, data_registro)
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS submissoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                grupo TEXT,
                numero_autor TEXT,
                arroba_autor TEXT,
                link TEXT,
                apenas_curtir BOOLEAN,
                data_registro TEXT
            )
        """)
        conn.commit()

@contextmanager
def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

init_db()