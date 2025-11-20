from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session, joinedload
from app.core.deps import get_db
from app.core.security import create_access_token, get_password_hash, verify_password
from app.db.schemas.auth import Token, UserRegister
from app.db.models.core_models import Rol, Membresia, Usuario

router = APIRouter(prefix="/auth", tags=["auth"])

def _get_or_create_role(db: Session, nombre: str = "Usuario") -> Rol:
    rol = db.query(Rol).filter_by(nombre=nombre).first()
    if not rol:
        rol = Rol(nombre=nombre)
        db.add(rol); db.commit(); db.refresh(rol)
    return rol

def _get_or_create_membership(db: Session, tipo: str) -> Membresia:
    mem = db.query(Membresia).filter_by(tipo=tipo).first()
    if not mem:
        max_dir = 0
        if tipo.lower() == "premium": max_dir = 3
        elif tipo.lower() == "estandar": max_dir = 1
        mem = Membresia(tipo=tipo, max_direcciones=max_dir)
        db.add(mem); db.commit(); db.refresh(mem)
    return mem

@router.post("/register", summary="Register")
def register(payload: UserRegister, db: Session = Depends(get_db)):
    if db.query(Usuario).filter_by(email=payload.email).first():
        raise HTTPException(status_code=400, detail="El email ya está registrado")

    rol = _get_or_create_role(db, "Usuario")
    mem = _get_or_create_membership(db, payload.membresia)

    u = Usuario(
        nombre=payload.nombre,
        email=payload.email,
        hash_password=get_password_hash(payload.password),
        rol_id=rol.id,
        membresia_id=mem.id,
        activo=True,
    )
    db.add(u); db.commit(); db.refresh(u)
    return {"message": "Usuario registrado exitosamente", "user_id": u.id, "email": u.email}

@router.post("/login/", response_model=Token, summary="Login")
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(Usuario).options(joinedload(Usuario.rol)).filter(Usuario.email == form.username).first()

    if not user or not verify_password(form.password, user.hash_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales inválidas",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.activo:
         raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Usuario inactivo")

    token_data = {
        "sub": str(user.id),
        "email": user.email,
        "rol": user.rol.nombre if user.rol else "Usuario"
    }
    access_token = create_access_token(token_data)

    # AQUI ESTA EL CAMBIO CLAVE: Devolvemos ID y Rol directamente
    return {
        "access_token": access_token, 
        "token_type": "bearer",
        "user_id": user.id,
        "rol_nombre": user.rol.nombre if user.rol else "Usuario"
    }
