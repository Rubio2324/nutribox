import json
import psycopg2
from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, Float, Boolean, text

def setup_database():
    # Conectar a PostgreSQL
    engine = create_engine("postgresql://nutribox_userr:gSH4v1l5VK2jPmdReYu2X5YeGfQJw6ke@dpg-d4hvh02li9vc73ef8p60-a.oregon-postgres.render.com/nutribox_db_5iaw?sslmode=require")
    
    # Definir la tabla alimentos
    metadata = MetaData()
    
    alimentos_table = Table('alimentos', metadata,
        Column('id', Integer, primary_key=True, autoincrement=True),
        Column('nombre', String(120), unique=True, nullable=False),
        Column('categoria', String(50), nullable=False),
        Column('kcal', Float, nullable=False),
        Column('proteinas', Float, nullable=False),
        Column('carbos', Float, nullable=False),
        Column('costo', Float, nullable=False),
        Column('imagen_url', String(500)),
        Column('activo', Boolean, default=True)
    )
    
    # Crear tablas
    metadata.create_all(engine)
    print("✅ Tablas creadas en PostgreSQL")
    
    return engine, alimentos_table

def migrate_alimentos(engine, alimentos_table):
    # Cargar backup local
    with open("backup_database.json", "r", encoding="utf-8") as f:
        backup_data = json.load(f)
    
    # Migrar alimentos
    alimentos = backup_data["alimentos"]
    print(f"🍎 Migrando {len(alimentos)} alimentos...")
    
    conn = engine.connect()
    count = 0
    
    for alimento in alimentos:
        try:
            # Insertar alimento
            conn.execute(
                alimentos_table.insert().values(
                    nombre=alimento["nombre"],
                    categoria=alimento["categoria"],
                    kcal=alimento["kcal"],
                    proteinas=alimento["proteinas"],
                    carbos=alimento["carbos"],
                    costo=alimento["costo"],
                    imagen_url=alimento.get("imagen_url"),
                    activo=alimento.get("activo", True)
                )
            )
            count += 1
            print(f"✅ {alimento['nombre']}")
        except Exception as e:
            print(f"⚠️ Error con {alimento['nombre']}: {e}")
    
    conn.close()
    print(f"🎉 Migración completada! {count} alimentos migrados")

if __name__ == "__main__":
    engine, alimentos_table = setup_database()
    migrate_alimentos(engine, alimentos_table)
