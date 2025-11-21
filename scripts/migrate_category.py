import sqlite3

def migrate():
    print('Migrando base de datos...')
    conn = sqlite3.connect('nutribox.db')
    cursor = conn.cursor()
    
    try:
        # Intentar agregar la columna categoria
        cursor.execute("ALTER TABLE alimentos ADD COLUMN categoria VARCHAR(50) DEFAULT 'Otros'")
        conn.commit()
        print('✅ Columna categoria agregada exitosamente.')
    except sqlite3.OperationalError as e:
        if 'duplicate column' in str(e):
            print('ℹ️ La columna categoria ya existía.')
        else:
            print(f'❌ Error: {e}')
    finally:
        conn.close()

if __name__ == "__main__":
    migrate()
