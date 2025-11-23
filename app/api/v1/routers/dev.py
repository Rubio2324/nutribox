from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text, select
from pydantic import BaseModel
from app.db.database import SessionLocal, Base, engine
from app.db.models.core_models import Usuario, Rol, Membresia
from app.core.security import get_password_hash
from app.core.deps import get_db

# Importamos todos los modelos para asegurar que el metadata los reconozca al borrar/crear
import app.db.models 

router = APIRouter(prefix="/dev", tags=["dev"])

# --- 1. CREAR ADMIN (Endpoint existente) ---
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

# --- 2. MIGRACIÓN FORZADA (Endpoint existente) ---
@router.post("/force-migration", summary="Forzar actualización de Base de Datos")
def force_db_migration(db: Session = Depends(get_db)):
    mensajes = []
    try:
        try:
            db.execute(text("ALTER TABLE menus_predeterminados ADD COLUMN seccion VARCHAR(50) DEFAULT 'Recomendados'"))
            mensajes.append("✅ Columna 'seccion' agregada.")
        except Exception: pass
        
        try:
            db.execute(text("ALTER TABLE menus_predeterminados ADD COLUMN etiqueta VARCHAR(50)"))
            mensajes.append("✅ Columna 'etiqueta' agregada.")
        except Exception: pass

        try:
            db.execute(text("ALTER TABLE alimentos ADD COLUMN categoria VARCHAR(50) DEFAULT 'Otros'"))
            mensajes.append("✅ Columna 'categoria' agregada.")
        except Exception: pass
        
        db.commit()
        return {"ok": True, "resultados": mensajes}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# --- 3. RESET TOTAL (NUEVO: LA SOLUCIÓN DEFINITIVA) ---
@router.post("/reset-database-dangerous", summary="☢️ BORRAR Y REINICIAR DB (PELIGROSO)")
def reset_database_dangerous():
    """
    ESTE ENDPOINT BORRA TODA LA BASE DE DATOS Y LA RECREA.
    Úsalo si tienes tablas corruptas o duplicadas.
    """
    try:
        # A. BORRAR TODO
        # (Drop all tables defined in Base.metadata)
        Base.metadata.drop_all(bind=engine)
        
        # B. CREAR TODO LIMPIO
        Base.metadata.create_all(bind=engine)
        
        # C. SEMILLA INICIAL (SEED)
        db = SessionLocal()
        
        # 1. Crear Roles
        db.add(Rol(nombre="Usuario"))
        db.add(Rol(nombre="Admin"))
        
        # 2. Crear Membresías
        db.add(Membresia(tipo="Free", max_direcciones=0))
        db.add(Membresia(tipo="Estandar", max_direcciones=1))
        db.add(Membresia(tipo="Premium", max_direcciones=3))
        
        db.commit()
        
        # 3. Crear Super Admin por defecto
        admin_role = db.scalar(select(Rol).where(Rol.nombre == "Admin"))
        premium_mem = db.scalar(select(Membresia).where(Membresia.tipo == "Premium"))
        
        admin = Usuario(
            nombre="Admin Inicial",
            email="admin@nutribox.com",  # <-- CREDENCIALES DEFAULT
            hash_password=get_password_hash("admin123"), # <-- PASSWORD
            rol_id=admin_role.id,
            membresia_id=premium_mem.id,
            activo=True
        )
        db.add(admin)
        db.commit()
        db.close()
        
        return {
            "ok": True, 
            "mensaje": "Base de datos reiniciada exitosamente.",
            "credenciales_admin": {
                "email": "admin@nutribox.com",
                "password": "admin123"
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Fallo crítico en reset: {str(e)}")
