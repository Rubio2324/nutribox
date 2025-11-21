from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import select
from app.core.deps import get_db, require_admin
from app.db.schemas.lunchbox import (
    LoncheraCreate, LoncheraRead, LoncheraUpdate,
    LoncheraItemCreate, LoncheraItemUpdate, LoncheraItemRead
)
from app.db.schemas.detail import LunchboxDetailFull
from app.crud import lunchbox as crud
from app.crud import detail as detail_crud
from app.db.models.lunchbox import Lonchera, LoncheraAlimento
from app.db.models.core_models import Hijo, Usuario
from app.db.models.alimento import Alimento

router = APIRouter(prefix="/lunchboxes", tags=["lunchboxes"])

# --- NUEVO ENDPOINT PARA ADMIN (Debe ir PRIMERO para evitar conflictos de ruta) ---
@router.get("/admin/all", summary="Listar todas las loncheras (Admin)")
def list_all_lunchboxes_admin(
    status: str | None = None, 
    db: Session = Depends(get_db),
    admin_user: Usuario = Depends(require_admin)
):
    """
    Lista todas las loncheras del sistema con detalles del padre, hijo y direccion.
    """
    # Query optimizada cargando relaciones (INCLUYENDO DIRECCION)
    query = select(Lonchera).options(
        joinedload(Lonchera.items).joinedload(LoncheraAlimento.alimento),
        joinedload(Lonchera.hijo).joinedload(Hijo.padre),
        joinedload(Lonchera.direccion) # <--- AGREGADO
    )
    
    # Filtro por estado si se envía (ej: "Confirmada")
    if status and status != "Todas":
        query = query.where(Lonchera.estado == status)
    
    # Ordenar: Las más recientes primero
    query = query.order_by(Lonchera.fecha.desc())

    # Ejecutar query (unique() es vital por los joins)
    loncheras = db.scalars(query).unique().all()
    
    results = []
    for l in loncheras:
        # Cálculo seguro de totales
        total_items = sum(item.cantidad for item in l.items)
        costo_total = sum((item.alimento.costo * item.cantidad) for item in l.items)
        
        # Validación de nulos por si se borró un usuario
        padre_nombre = l.hijo.padre.nombre if l.hijo and l.hijo.padre else "Usuario Eliminado"
        padre_email = l.hijo.padre.email if l.hijo and l.hijo.padre else "-"
        hijo_nombre = l.hijo.nombre if l.hijo else "Hijo Eliminado"

        # Formatear Dirección
        direccion_str = "Sin dirección asignada"
        if l.direccion:
            direccion_str = f"{l.direccion.etiqueta}: {l.direccion.direccion} ({l.direccion.ciudad})"

        results.append({
            "id": l.id,
            "fecha": l.fecha,
            "estado": l.estado,
            "padre_nombre": padre_nombre,
            "padre_email": padre_email,
            "hijo_nombre": hijo_nombre,
            "total_items": total_items,
            "costo_total": costo_total,
            "direccion_entrega": direccion_str, # <--- NUEVO CAMPO
            "items_detalle": [f"{int(i.cantidad)}x {i.alimento.nombre}" for i in l.items]
        })
        
    return results

@router.get("/", response_model=list[LoncheraRead], summary="Listar loncheras")
def list_lunchboxes(
    hijo_id: int | None = None,
    es_predeterminada: bool | None = None,
    db: Session = Depends(get_db)
):
    return crud.list_(db, hijo_id=hijo_id, es_predeterminada=es_predeterminada)

@router.get("/{lunchbox_id}", response_model=LoncheraRead, summary="Obtener una lonchera")
def get_lunchbox(lunchbox_id: int, db: Session = Depends(get_db)):
    obj = crud.get_by_id(db, lunchbox_id)
    if not obj: raise HTTPException(status_code=404, detail="No encontrado")
    return obj

@router.get("/{lunchbox_id}/items", response_model=list[LoncheraItemRead], summary="Listar items de una lonchera")
def list_lunchbox_items(lunchbox_id: int, db: Session = Depends(get_db)):
    return crud.list_items(db, lunchbox_id)

@router.get("/{lunchbox_id}/detail", response_model=LunchboxDetailFull, summary="Detalle completo con nutrición")
def get_lunchbox_detail(lunchbox_id: int, db: Session = Depends(get_db)):
    data = detail_crud.get_lunchbox_detail_full(db, lunchbox_id)
    if not data: raise HTTPException(status_code=404, detail="No encontrado")
    return data

@router.post("/", response_model=LoncheraRead, status_code=status.HTTP_201_CREATED, summary="Crear lonchera")
def create_lunchbox(payload: LoncheraCreate, db: Session = Depends(get_db)):
    try:
        return crud.create(db, payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.patch("/{lunchbox_id}", response_model=LoncheraRead, summary="Actualizar lonchera")
def update_lunchbox(lunchbox_id: int, payload: LoncheraUpdate, db: Session = Depends(get_db)):
    obj = crud.get_by_id(db, lunchbox_id)
    if not obj: raise HTTPException(status_code=404, detail="No encontrado")
    try:
        return crud.update(db, obj, payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/{lunchbox_id}/items", status_code=status.HTTP_201_CREATED, summary="Agregar alimento a lonchera")
def add_item(lunchbox_id: int, item: LoncheraItemCreate, db: Session = Depends(get_db)):
    try:
        crud.add_item(db, lunchbox_id, item); return {"ok": True}
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.patch("/{lunchbox_id}/items/{alimento_id}", status_code=status.HTTP_200_OK, summary="Actualizar cantidad")
def update_item(lunchbox_id: int, alimento_id: int, payload: LoncheraItemUpdate, db: Session = Depends(get_db)):
    try:
        crud.update_item(db, lunchbox_id, alimento_id, payload); return {"ok": True}
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.delete("/{lunchbox_id}/items/{alimento_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Quitar alimento")
def remove_item(lunchbox_id: int, alimento_id: int, db: Session = Depends(get_db)):
    try:
        crud.remove_item(db, lunchbox_id, alimento_id); return
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.delete("/{lunchbox_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Eliminar lonchera")
def delete_lunchbox(lunchbox_id: int, db: Session = Depends(get_db)):
    try:
        crud.delete(db, lunchbox_id)
        return
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))
