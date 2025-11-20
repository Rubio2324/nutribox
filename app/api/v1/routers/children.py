from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.deps import get_db, get_current_user
from app.db.schemas.child import HijoCreate, HijoRead, HijoUpdate
from app.db.schemas.detail import ChildDetail
from app.crud import child as crud
from app.crud import detail as detail_crud
from app.db.models.core_models import Usuario

from app.crud.detail import get_advanced_statistics
from app.db.schemas.detail import AdvancedStatsResponse

router = APIRouter(prefix="/children", tags=["children"])

@router.get("/", response_model=list[HijoRead])
def list_children(usuario_id: int, db: Session = Depends(get_db)):
    return crud.list_by_user(db, usuario_id)

@router.get("/{child_id}", response_model=HijoRead)
def get_child(child_id: int, db: Session = Depends(get_db)):
    obj = crud.get_by_id(db, child_id)
    if not obj: raise HTTPException(404, "No encontrado")
    return obj

@router.get("/{child_id}/detail", response_model=ChildDetail)
def get_child_detail(child_id: int, db: Session = Depends(get_db)):
    data = detail_crud.get_child_detail(db, child_id)
    if not data: raise HTTPException(404, "No encontrado")
    return data

# --- ENDPOINT ESTADÍSTICAS (PREMIUM) ---
@router.get("/{child_id}/statistics", response_model=AdvancedStatsResponse)
def get_child_statistics(
    child_id: int, 
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    hijo = crud.get_by_id(db, child_id)
    if not hijo: raise HTTPException(404, "Hijo no encontrado")
    
    if hijo.usuario_id != current_user.id and current_user.rol.nombre != "Admin":
         raise HTTPException(403, "Sin permisos")

    try:
        return get_advanced_statistics(db, child_id)
    except ValueError as e:
        raise HTTPException(404, str(e))

@router.post("/", response_model=HijoRead, status_code=status.HTTP_201_CREATED)
def create_child(payload: HijoCreate, db: Session = Depends(get_db)):
    try: return crud.create(db, payload)
    except ValueError as e: raise HTTPException(400, str(e))

@router.patch("/{child_id}", response_model=HijoRead)
def update_child(child_id: int, payload: HijoUpdate, db: Session = Depends(get_db)):
    return crud.update(db, crud.get_by_id(db, child_id), payload)

@router.delete("/{child_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_child(child_id: int, db: Session = Depends(get_db)):
    crud.delete(db, crud.get_by_id(db, child_id)); return
