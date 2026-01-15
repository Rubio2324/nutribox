# scripts/migrate_data.py
import json
import psycopg2

def migrate_alimentos():
    # Cargar backup local
    with open('backup_database.json', 'r', encoding='utf-8') as f:
        backup_data = json.load(f)
    
    # Conectar a PostgreSQL
    conn = psycopg2.connect('postgresql://nutribox_userr:gSH4v1l5VK2jPmdReYu2X5YeGfQJw6ke@dpg-d4hvh02li9vc73ef8p60-a.oregon-postgres.render.com/nutribox_db_5iaw?sslmode=require')
    cur = conn.cursor()
    
    # Migrar alimentos
    alimentos = backup_data['alimentos']
    print(f"🍎 Migrando {len(alimentos)} alimentos...")
    
    for alimento in alimentos:
        try:
            cur.execute("""
                INSERT INTO alimentos (nombre, categoria, kcal, proteinas, carbos, costo, imagen_url, activo)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (nombre) DO NOTHING
            """, (
                alimento['nombre'], alimento['categoria'], alimento['kcal'],
                alimento['proteinas'], alimento['carbos'], alimento['costo'],
                alimento.get('imagen_url'), alimento.get('activo', True)
            ))
        except Exception as e:
            print(f"⚠️ Error con {alimento['nombre']}: {e}")
    
    conn.commit()
    cur.close()
    conn.close()
    print("✅ Migración completada!")

if __name__ == "__main__":
    migrate_alimentos()
