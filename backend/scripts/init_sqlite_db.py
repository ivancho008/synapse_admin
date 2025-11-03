import os
import sqlite3
from backend.app import create_app

def init_sqlite_db():
    app = create_app()
    db_path = os.path.join(os.path.dirname(__file__), 'dev.sqlite')
    
    # Si el archivo existe, lo eliminamos para empezar desde cero
    if os.path.exists(db_path):
        os.remove(db_path)
    
    # Crear un nuevo archivo SQLite
    conn = sqlite3.connect(db_path)
    conn.close()
    print(f"Base de datos SQLite creada en: {db_path}")

if __name__ == '__main__':
    init_sqlite_db()