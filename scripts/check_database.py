import psycopg2

def check_database():
    conn = psycopg2.connect('postgresql://nutribox_userr:gSH4v1l5VK2jPmdReYu2X5YeGfQJw6ke@dpg-d4hvh02li9vc73ef8p60-a.oregon-postgres.render.com/nutribox_db_5iaw?sslmode=require')
    cur = conn.cursor()
    
    # Verificar si la tabla existe
    cur.execute("""
        SELECT EXISTS (
            SELECT FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_name = 'alimentos'
        );
    """)
    tabla_existe = cur.fetchone()[0]
    print(f"📋 ¿Tabla 'alimentos' existe? {tabla_existe}")
    
    if tabla_existe:
        # Verificar estructura de la tabla
        cur.execute("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = 'alimentos' 
            ORDER BY ordinal_position;
        """)
        columnas = cur.fetchall()
        print("🔍 Estructura de la tabla:")
        for columna in columnas:
            print(f"   - {columna[0]}: {columna[1]}")
        
        # Contar registros
        cur.execute('SELECT COUNT(*) FROM alimentos')
        count = cur.fetchone()[0]
        print(f"🍎 Total de alimentos: {count}")
        
        # Mostrar algunos alimentos si existen
        if count > 0:
            cur.execute('SELECT nombre, categoria FROM alimentos LIMIT 5')
            alimentos = cur.fetchall()
            print("📝 Primeros 5 alimentos:")
            for alimento in alimentos:
                print(f"   - {alimento[0]} ({alimento[1]})")
    
    cur.close()
    conn.close()

check_database()
