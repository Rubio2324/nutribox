import sys
import os
# Añadir el directorio raíz al path para poder importar 'app'
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import select
from app.db.database import SessionLocal
from app.db.models.core_models import Usuario, Rol, Membresia
from app.core.security import get_password_hash

def create_admin():
    db = SessionLocal()
    try:
        print("--- Iniciando Creación de Super Admin ---")
        
        # 1. Asegurar Rol Admin
        admin_role = db.scalar(select(Rol).where(Rol.nombre == "Admin"))
        if not admin_role:
            admin_role = Rol(nombre="Admin")
            db.add(admin_role)
            db.commit()
            print("✅ Rol 'Admin' creado.")
        
        # 2. Asegurar Membresía Premium
        premium_mem = db.scalar(select(Membresia).where(Membresia.tipo == "Premium"))
        if not premium_mem:
            premium_mem = Membresia(tipo="Premium", max_direcciones=3)
            db.add(premium_mem)
            db.commit()
            print("✅ Membresía 'Premium' creada.")

        # 3. Datos del Admin
        email = input("Introduce el email para el Admin: ")
        password = input("Introduce la contraseña: ")
        
        # Verificar si existe
        user = db.scalar(select(Usuario).where(Usuario.email == email))
        
        if user:
            print(f"⚠️ El usuario {email} ya existe. Actualizando a Admin...")
            user.rol_id = admin_role.id
            user.membresia_id = premium_mem.id
            user.hash_password = get_password_hash(password)
            user.activo = True
        else:
            print(f"✨ Creando nuevo usuario Admin: {email}")
            user = Usuario(
                nombre="Super Admin",
                email=email,
                hash_password=get_password_hash(password),
                rol_id=admin_role.id,
                membresia_id=premium_mem.id,
                activo=True
            )
            db.add(user)
        
        db.commit()
        print("🚀 ¡ÉXITO! Ahora puedes iniciar sesión como Admin.")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    create_admin()
