from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from app.db.database import SessionLocal
from sqlalchemy import select, delete
from app.db.models.core_models import Usuario, Rol, Membresia, Hijo
from app.db.models.address import Direccion
from app.db.models.alimento import Alimento
from app.db.models.lunchbox import Lonchera, LoncheraAlimento
from app.core.security import get_password_hash # Importante para la contraseña

router = APIRouter(prefix="/dev", tags=["dev"])

# ---------- CREAR ADMIN (SOLUCIÓN RENDER FREE) ----------

class AdminPayload(BaseModel):
    email: str
    password: str

@router.post("/create-super-admin", summary="Crear Admin desde Web (Bypass Shell)")
def create_super_admin_web(payload: AdminPayload):
    db = SessionLocal()
    try:
        # 1. Asegurar Rol Admin
        admin_role = db.scalar(select(Rol).where(Rol.nombre == "Admin"))
        if not admin_role:
            admin_role = Rol(nombre="Admin")
            db.add(admin_role)
            db.commit()
        
        # 2. Asegurar Membresía Premium
        premium_mem = db.scalar(select(Membresia).where(Membresia.tipo == "Premium"))
        if not premium_mem:
            premium_mem = Membresia(tipo="Premium", max_direcciones=3)
            db.add(premium_mem)
            db.commit()

        # 3. Buscar o Crear Usuario
        user = db.scalar(select(Usuario).where(Usuario.email == payload.email))
        
        if user:
            # Si existe, lo volvemos Admin
            user.rol_id = admin_role.id
            user.membresia_id = premium_mem.id
            user.hash_password = get_password_hash(payload.password)
            user.activo = True
            msg = "Usuario existente actualizado a ADMIN."
        else:
            # Si no existe, lo creamos
            user = Usuario(
                nombre="Super Admin",
                email=payload.email,
                hash_password=get_password_hash(payload.password),
                rol_id=admin_role.id,
                membresia_id=premium_mem.id,
                activo=True
            )
            db.add(user)
            msg = "Nuevo usuario ADMIN creado."
        
        db.commit()
        return {"ok": True, "mensaje": msg, "email": payload.email}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

# ---------- Seeds / Inspect (El resto sigue igual) ----------

@router.post("/seed", summary="Seed de datos demo (DEV)")
def seed():
    db = SessionLocal()
    try:
        # Crear Roles Básicos si no existen
        for r_name in ["Usuario", "Admin"]:
            if not db.query(Rol).filter_by(nombre=r_name).first():
                db.add(Rol(nombre=r_name))
        
        # Crear Membresias si no existen
        mems = [("Free", 0), ("Estandar", 1), ("Premium", 3)]
        for m_type, m_limit in mems:
            if not db.query(Membresia).filter_by(tipo=m_type).first():
                db.add(Membresia(tipo=m_type, max_direcciones=m_limit))
        
        db.commit()

        # Usuario Demo
        rol = db.query(Rol).filter_by(nombre="Usuario").first()
        mem = db.query(Membresia).filter_by(tipo="Premium").first()
        
        u = db.query(Usuario).filter_by(email="demo@nutribox.com").first()
        if not u:
            u = Usuario(nombre="Demo", email="demo@nutribox.com", hash_password="x", rol_id=rol.id, membresia_id=mem.id)
            db.add(u); db.commit(); db.refresh(u)

        return {"ok": True, "msg": "Datos base creados"}
    finally:
        db.close()
