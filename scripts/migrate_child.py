import sqlite3

def migrate_child():
    print('Migrando tabla hijos...')
    conn = sqlite3.connect('nutribox.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute("ALTER TABLE hijos ADD COLUMN fecha_nacimiento DATE")
        print('✅ Columna fecha_nacimiento agregada.')
    except sqlite3.OperationalError:
        print('ℹ️ Columna fecha_nacimiento ya existe.')

    try:
        cursor.execute("ALTER TABLE hijos ADD COLUMN imagen_url VARCHAR(500)")
        print('✅ Columna imagen_url agregada.')
    except sqlite3.OperationalError:
        print('ℹ️ Columna imagen_url ya existe.')

    conn.commit()
    conn.close()

if __name__ == "__main__":
    migrate_child()
