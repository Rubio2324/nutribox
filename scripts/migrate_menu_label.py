import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sqlite3
from app.core.config import settings

def migrate():
    print("--- Migrando Menús: Agregando Etiquetas ---")
    db_path = settings.DATABASE_URL.replace("sqlite:///", "")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute("ALTER TABLE menus_predeterminados ADD COLUMN etiqueta VARCHAR(50)")
        print("✅ Columna 'etiqueta' agregada exitosamente.")
    except sqlite3.OperationalError as e:
        if 'duplicate column' in str(e):
            print("ℹ️ La columna 'etiqueta' ya existía.")
        else:
            print(f"❌ Error: {e}")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    migrate()
