from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.deps import get_db, require_admin
from app.db.schemas.food import AlimentoCreate, AlimentoUpdate, AlimentoRead
from app.crud import alimento as crud
from app.db.models.core_models import Usuario

router = APIRouter(prefix="/foods", tags=["foods"])

@router.get("/", response_model=list[AlimentoRead], summary="Listar alimentos")
def list_foods(
    only_active: str = Query("true", description="true=activos, false=inactivos, all=todos"),
    db: Session = Depends(get_db)
):
    return crud.list_(db, only_active=only_active)

@router.get("/{food_id}", response_model=AlimentoRead, summary="Obtener un alimento")
def get_food(food_id: int, db: Session = Depends(get_db)):
    obj = crud.get_by_id(db, food_id)
    if not obj:
        raise HTTPException(status_code=404, detail="No encontrado")
    return obj

# --- Endpoints protegidos ---

@router.post("/", response_model=AlimentoRead, status_code=status.HTTP_201_CREATED, summary="Crear alimento (Admin Only)")
def create_food(
    payload: AlimentoCreate,
    db: Session = Depends(get_db),
    admin_user: Usuario = Depends(require_admin)
):
    if crud.exists_by_name(db, payload.nombre):
        raise HTTPException(status_code=400, detail="El alimento ya existe")
    return crud.create(db, payload)

@router.patch("/{food_id}", response_model=AlimentoRead, summary="Actualizar alimento (Admin Only)")
def update_food(
    food_id: int,
    payload: AlimentoUpdate,
    db: Session = Depends(get_db),
    admin_user: Usuario = Depends(require_admin)
):
    obj = crud.get_by_id(db, food_id)
    if not obj:
        raise HTTPException(status_code=404, detail="No encontrado")
    return crud.update(db, obj, payload)

@router.delete("/{food_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Desactivar alimento (Soft Delete)")
def delete_food(
    food_id: int,
    db: Session = Depends(get_db),
    admin_user: Usuario = Depends(require_admin)
):
    obj = crud.get_by_id(db, food_id)
    if not obj:
        raise HTTPException(status_code=404, detail="No encontrado")
    crud.soft_delete(db, obj)
    return

@router.delete("/{food_id}/force", status_code=status.HTTP_204_NO_CONTENT, summary="Eliminar alimento permanentemente")
def delete_food_force(
    food_id: int,
    db: Session = Depends(get_db),
    admin_user: Usuario = Depends(require_admin)
):
    """Elimina el alimento y sus referencias en loncheras (Hard Delete)."""
    obj = crud.get_by_id(db, food_id)
    if not obj:
        raise HTTPException(status_code=404, detail="No encontrado")
    crud.delete_permanently(db, obj)
    return
