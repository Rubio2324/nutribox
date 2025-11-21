import sqlite3
import os

db_path = 'nutribox.db'

if not os.path.exists(db_path):
    print(f"❌ No se encuentra la base de datos en {db_path}")
    exit()

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print(f"{'ID':<5} {'NOMBRE':<15} {'FECHA NACIMIENTO':<20} {'TIENE FOTO?'}")
    print("-" * 60)
    
    cursor.execute("SELECT id, nombre, fecha_nacimiento, imagen_url FROM hijos")
    rows = cursor.fetchall()
    
    for row in rows:
        id_h, nombre, fecha, img = row
        tiene_foto = '✅ SÍ' if img and len(img) > 5 else '❌ NO'
        fecha_str = str(fecha) if fecha else '❌ NULL'
        print(f"{id_h:<5} {nombre:<15} {fecha_str:<20} {tiene_foto}")

    conn.close()

except Exception as e:
    print(f"❌ Error leyendo BD: {e}")
