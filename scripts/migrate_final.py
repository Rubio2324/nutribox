import json
import psycopg2

def migrate_with_transaction():
    # Cargar backup local
    with open("backup_database.json", "r", encoding="utf-8") as f:
        backup_data = json.load(f)
    
    # Conectar a PostgreSQL
    conn = psycopg2.connect('postgresql://nutribox_userr:gSH4v1l5VK2jPmdReYu2X5YeGfQJw6ke@dpg-d4hvh02li9vc73ef8p60-a.oregon-postgres.render.com/nutribox_db_5iaw?sslmode=require')
    cur = conn.cursor()
    
    # Iniciar transacción explícita
    conn.autocommit = False
    
    try:
        # Crear tabla si no existe
        cur.execute("""
            CREATE TABLE IF NOT EXISTS alimentos (
                id SERIAL PRIMARY KEY,
                nombre VARCHAR(120) UNIQUE NOT NULL,
                categoria VARCHAR(50) NOT NULL,
                kcal FLOAT NOT NULL,
                proteinas FLOAT NOT NULL,
                carbos FLOAT NOT NULL,
                costo FLOAT NOT NULL,
                imagen_url VARCHAR(500),
                activo BOOLEAN DEFAULT TRUE
            );
        """)
        print("✅ Tabla creada/verificada")
        
        # Migrar alimentos
        alimentos = backup_data["alimentos"]
        print(f"🍎 Migrando {len(alimentos)} alimentos...")
        
        count = 0
        for alimento in alimentos:
            # Limpiar imagen_url
            imagen_url = alimento.get("imagen_url")
            if imagen_url and len(imagen_url) > 500:
                imagen_url = "https://via.placeholder.com/300x200?text=Imagen+No+Disponible"
            
            # Convertir activo a booleano (1 -> True, 0 -> False)
            activo = alimento.get("activo", True)
            if isinstance(activo, int):
                activo = bool(activo)
            
            # Insertar alimento
            cur.execute("""
                INSERT INTO alimentos (nombre, categoria, kcal, proteinas, carbos, costo, imagen_url, activo)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (nombre) DO NOTHING
            """, (
                alimento["nombre"], alimento["categoria"], alimento["kcal"],
                alimento["proteinas"], alimento["carbos"], alimento["costo"],
                imagen_url, activo
            ))
            
            if cur.rowcount > 0:
                count += 1
                print(f"✅ {alimento['nombre']}")
        
        # Hacer commit explícito
        conn.commit()
        print(f"🎉 Migración completada! {count} alimentos migrados")
        
    except Exception as e:
        # Rollback en caso de error
        conn.rollback()
        print(f"❌ Error: {e}")
    
    finally:
        cur.close()
        conn.close()

if __name__ == "__main__":
    migrate_with_transaction()
