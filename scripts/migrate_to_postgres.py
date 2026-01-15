# scripts/migrate_to_postgres.py
import json
import os
import psycopg2
from sqlalchemy import create_engine
from app.core.config import settings

def migrate_data():
    # Cargar backup
    with open('backup_database.json', 'r', encoding='utf-8') as f:
        backup_data = json.load(f)
    
    # Conectar a PostgreSQL
    database_url = "postgresql://nutribox_user:tu_password@dpg-d4hvh02li9vc73ef8p60-a.oregon-postgres.render.com/nutribox_db_5iaw"
    engine = create_engine(database_url)
    
    # Migrar alimentos
    alimentos = backup_data['alimentos']
    print(f"🍎 Migrando {len(alimentos)} alimentos...")
    
    for alimento in alimentos:
        # Insertar cada alimento
        query = """
        INSERT INTO alimentos (nombre, categoria, kcal, proteinas, carbos, costo, imagen_url, activo)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (nombre) DO NOTHING
        """
        values = (
            alimento['nombre'], alimento['categoria'], alimento['kcal'],
            alimento['proteinas'], alimento['carbos'], alimento['costo'],
            alimento.get('imagen_url'), alimento.get('activo', True)
        )
        engine.execute(query, values)
    
    print("✅ Migración completada!")

if __name__ == "__main__":
    migrate_data()
