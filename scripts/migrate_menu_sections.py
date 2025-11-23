import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sqlite3
from app.core.config import settings

def migrate():
    print("--- Migrando Menús a Secciones ---")
    # Extraer ruta de sqlite si es local
    db_path = settings.DATABASE_URL.replace("sqlite:///", "")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Agregar columna seccion
        cursor.execute("ALTER TABLE menus_predeterminados ADD COLUMN seccion VARCHAR(50) DEFAULT 'Recomendados'")
        print("✅ Columna 'seccion' agregada.")
    except sqlite3.OperationalError as e:
        if 'duplicate column' in str(e):
            print("ℹ️ La columna 'seccion' ya existía.")
        else:
            print(f"❌ Error: {e}")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    migrate()
