from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import select
from app.core.deps import get_db, require_admin
from app.db.schemas.user import UserRead, UserUpdate
from app.db.schemas.detail import UserDetail, MembresiaMini
from app.crud import user as crud
from app.crud import detail as detail_crud
from app.db.models.core_models import Usuario, Membresia

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/", response_model=list[UserRead], summary="Listar todos los usuarios")
def list_users(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_admin)
):
    """Lista todos los usuarios (Solo Admin) incluyendo su rol."""
    users = db.scalars(
        select(Usuario)
        .options(joinedload(Usuario.rol))
        .offset(skip)
        .limit(limit)
    ).all()
    return users

@router.get("/membresias/list", response_model=list[MembresiaMini], summary="Listar tipos de membresía")
def list_memberships(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_admin)
):
    """Obtiene la lista de planes. Si no existen, los crea automáticamente (Auto-Seed)."""
    required_plans = [
        {"tipo": "Free", "max_direcciones": 0},
        {"tipo": "Estandar", "max_direcciones": 1},
        {"tipo": "Premium", "max_direcciones": 3}
    ]
    for plan_data in required_plans:
        exists = db.query(Membresia).filter_by(tipo=plan_data["tipo"]).first()
        if not exists:
            new_plan = Membresia(tipo=plan_data["tipo"], max_direcciones=plan_data["max_direcciones"])
            db.add(new_plan)
    db.commit()
    return db.scalars(select(Membresia)).all()

@router.get("/{user_id}", response_model=UserRead, summary="Obtener un usuario por ID")
def get_user(user_id: int, db: Session = Depends(get_db)):
    obj = crud.get_by_id(db, user_id)
    if not obj: raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return obj

@router.get("/{user_id}/detail", response_model=UserDetail, summary="Detalle completo del usuario")
def get_user_detail(user_id: int, db: Session = Depends(get_db)):
    data = detail_crud.get_user_detail(db, user_id)
    if not data: raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return data

@router.patch("/{user_id}", response_model=UserRead, summary="Actualizar usuario")
def update_user(
    user_id: int, 
    payload: UserUpdate, 
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_admin)
):
    obj = crud.get_by_id(db, user_id)
    if not obj: raise HTTPException(status_code=404, detail="Usuario no encontrado")
    try:
        updated_user = crud.update(db, obj, payload)
        return db.scalar(
            select(Usuario)
            .options(joinedload(Usuario.rol))
            .where(Usuario.id == updated_user.id)
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Desactivar usuario (Soft Delete)")
def deactivate_user(
    user_id: int, 
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_admin)
):
    obj = crud.get_by_id(db, user_id)
    if not obj: raise HTTPException(status_code=404, detail="Usuario no encontrado")
    crud.deactivate(db, obj)
    return

@router.delete("/{user_id}/force", status_code=status.HTTP_204_NO_CONTENT, summary="Eliminar usuario permanentemente")
def delete_user_force(
    user_id: int, 
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_admin)
):
    """Elimina un usuario de la base de datos permanentemente (Hard Delete)."""
    obj = crud.get_by_id(db, user_id)
    if not obj: raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    # Evitar que un admin se borre a sí mismo
    if obj.id == current_user.id:
         raise HTTPException(status_code=400, detail="No puedes eliminar tu propia cuenta.")

    crud.delete_permanently(db, obj)
    return
