from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from pydantic import BaseModel
from app.db.database import SessionLocal
from sqlalchemy import select
from app.db.models.core_models import Usuario, Rol, Membresia
from app.core.security import get_password_hash
from app.core.deps import get_db

router = APIRouter(prefix="/dev", tags=["dev"])

# ---------- CREAR ADMIN ----------

class AdminPayload(BaseModel):
    email: str
    password: str

@router.post("/create-super-admin", summary="Crear Admin Web")
def create_super_admin_web(payload: AdminPayload):
    db = SessionLocal()
    try:
        # Roles y Membresías
        if not db.scalar(select(Rol).where(Rol.nombre == "Admin")):
            db.add(Rol(nombre="Admin"))
        
        if not db.scalar(select(Membresia).where(Membresia.tipo == "Premium")):
            db.add(Membresia(tipo="Premium", max_direcciones=3))
        
        db.commit()

        # Usuario
        user = db.scalar(select(Usuario).where(Usuario.email == payload.email))
        admin_role = db.scalar(select(Rol).where(Rol.nombre == "Admin"))
        premium_mem = db.scalar(select(Membresia).where(Membresia.tipo == "Premium"))
        
        if user:
            user.rol_id = admin_role.id
            user.membresia_id = premium_mem.id
            user.hash_password = get_password_hash(payload.password)
            user.activo = True
            msg = "Usuario actualizado a ADMIN."
        else:
            user = Usuario(
                nombre="Super Admin",
                email=payload.email,
                hash_password=get_password_hash(payload.password),
                rol_id=admin_role.id,
                membresia_id=premium_mem.id,
                activo=True
            )
            db.add(user)
            msg = "Usuario ADMIN creado."
        
        db.commit()
        return {"ok": True, "mensaje": msg}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

# ---------- MIGRACIÓN DE EMERGENCIA (LA SOLUCIÓN) ----------

@router.post("/force-migration", summary="Forzar actualización de Base de Datos (Nube)")
def force_db_migration(db: Session = Depends(get_db)):
    """
    Ejecuta comandos SQL directos para agregar columnas faltantes en producción.
    Funciona tanto para SQLite (Local) como PostgreSQL (Render).
    """
    mensajes = []
    try:
        # 1. Agregar columna 'seccion' a Menus
        try:
            db.execute(text("ALTER TABLE menus_predeterminados ADD COLUMN seccion VARCHAR(50) DEFAULT 'Recomendados'"))
            mensajes.append("✅ Columna 'seccion' agregada a menus.")
        except Exception as e:
            mensajes.append(f"ℹ️ Info Menus Seccion: {str(e).splitlines()[0]}")

        # 2. Agregar columna 'etiqueta' a Menus
        try:
            db.execute(text("ALTER TABLE menus_predeterminados ADD COLUMN etiqueta VARCHAR(50)"))
            mensajes.append("✅ Columna 'etiqueta' agregada a menus.")
        except Exception as e:
            mensajes.append(f"ℹ️ Info Menus Etiqueta: {str(e).splitlines()[0]}")

        # 3. Agregar columna 'categoria' a Alimentos
        try:
            db.execute(text("ALTER TABLE alimentos ADD COLUMN categoria VARCHAR(50) DEFAULT 'Otros'"))
            mensajes.append("✅ Columna 'categoria' agregada a alimentos.")
        except Exception as e:
            mensajes.append(f"ℹ️ Info Alimentos Categoria: {str(e).splitlines()[0]}")

        # 4. Agregar columna 'fecha_nacimiento' a Hijos
        try:
            # Nota: En Postgres DATE es nativo, en SQLite es texto. SQLAlchemy lo maneja, pero el alter raw depende del motor.
            # Usamos sintaxis genérica compatible.
            db.execute(text("ALTER TABLE hijos ADD COLUMN fecha_nacimiento DATE"))
            mensajes.append("✅ Columna 'fecha_nacimiento' agregada a hijos.")
        except Exception as e:
            mensajes.append(f"ℹ️ Info Hijos Fecha: {str(e).splitlines()[0]}")

        # 5. Agregar columna 'imagen_url' a Hijos
        try:
            db.execute(text("ALTER TABLE hijos ADD COLUMN imagen_url VARCHAR(500)"))
            mensajes.append("✅ Columna 'imagen_url' agregada a hijos.")
        except Exception as e:
            mensajes.append(f"ℹ️ Info Hijos Imagen: {str(e).splitlines()[0]}")
        
        db.commit()
        return {"ok": True, "resultados": mensajes}
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error crítico en migración: {str(e)}")
