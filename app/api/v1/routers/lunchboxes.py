from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import select
import random
from app.core.deps import get_db, require_admin
from app.db.schemas.lunchbox import (
    LoncheraCreate, LoncheraRead, LoncheraUpdate,
    LoncheraItemCreate, LoncheraItemUpdate, LoncheraItemRead,
    RecommendationRequest 
)
from app.db.schemas.food import AlimentoRead
from app.db.schemas.detail import LunchboxDetailFull
from app.crud import lunchbox as crud
from app.crud import detail as detail_crud
from app.db.models.lunchbox import Lonchera, LoncheraAlimento
from app.db.models.core_models import Hijo, Usuario
from app.db.models.alimento import Alimento
from app.db.models.restriction import Restriccion

router = APIRouter(prefix="/lunchboxes", tags=["lunchboxes"])

# --- ENDPOINT DE RECOMENDACIÓN INTELIGENTE ---
@router.post("/recommend", response_model=list[AlimentoRead], summary="Recomendar lonchera balanceada por presupuesto")
def recommend_lunchbox(
    payload: RecommendationRequest,
    db: Session = Depends(get_db)
):
    restricciones = db.scalars(select(Restriccion).where(Restriccion.hijo_id == payload.hijo_id)).all()
    alimentos_prohibidos_ids = {r.alimento_id for r in restricciones if r.tipo == "alergia" and r.alimento_id}
    textos_prohibidos = [r.texto.lower() for r in restricciones if r.tipo == "prohibido" and r.texto]

    alimentos = db.scalars(select(Alimento).where(Alimento.activo == True)).all()
    
    alimentos_seguros = []
    for a in alimentos:
        if a.id in alimentos_prohibidos_ids: continue
        if any(t in a.nombre.lower() for t in textos_prohibidos): continue
        if a.costo > payload.presupuesto_maximo: continue
        alimentos_seguros.append(a)

    grupos = { "Proteínas": [], "Granos": [], "Verduras": [], "Frutas": [], "Bebidas": [], "Otros": [] }

    for a in alimentos_seguros:
        cat = a.categoria
        if cat in grupos: grupos[cat].append(a)
        elif cat == "Lácteos" or "Jugo" in a.nombre: grupos["Bebidas"].append(a)
        else: grupos["Otros"].append(a)

    seleccion = []
    costo_actual = 0.0
    categorias_prioridad = ["Proteínas", "Granos", ["Frutas", "Verduras"], "Bebidas"]

    for cat_target in categorias_prioridad:
        candidatos = []
        if isinstance(cat_target, list): candidatos = grupos["Frutas"] + grupos["Verduras"]
        else: candidatos = grupos.get(cat_target, []) if cat_target in grupos else grupos.get("Otros", [])
        
        if not candidatos: continue
        random.shuffle(candidatos)

        for item in candidatos:
            if costo_actual + item.costo <= payload.presupuesto_maximo:
                seleccion.append(item)
                costo_actual += item.costo
                break
    
    if not seleccion: raise HTTPException(status_code=404, detail="No se encontraron alimentos que se ajusten a ese presupuesto.")
    return seleccion

# --- ENDPOINTS EXISTENTES ---

@router.get("/admin/all", summary="Listar todas las loncheras (Admin)")
def list_all_lunchboxes_admin(
    status: str | None = None, 
    db: Session = Depends(get_db),
    admin_user: Usuario = Depends(require_admin)
):
    query = select(Lonchera).options(
        joinedload(Lonchera.items).joinedload(LoncheraAlimento.alimento),
        joinedload(Lonchera.hijo).joinedload(Hijo.padre),
        joinedload(Lonchera.direccion)
    )
    if status and status != "Todas":
        query = query.where(Lonchera.estado == status)
    query = query.order_by(Lonchera.fecha.desc())
    loncheras = db.scalars(query).unique().all()
    
    results = []
    for l in loncheras:
        if not l.hijo or not l.hijo.padre: continue

        total_items = sum(item.cantidad for item in l.items)
        
        # --- CORRECCIÓN DE SEGURIDAD ---
        # Si el alimento fue borrado (Hard Delete), item.alimento es None.
        # Usamos 'if item.alimento else 0' para evitar el crash.
        costo_total = sum(
            ((item.alimento.costo if item.alimento else 0) * item.cantidad) 
            for item in l.items
        )
        
        items_desc = []
        for i in l.items:
            nombre = i.alimento.nombre if i.alimento else "Item Eliminado"
            items_desc.append(f"{int(i.cantidad)}x {nombre}")

        padre_nombre = l.hijo.padre.nombre
        padre_email = l.hijo.padre.email
        hijo_nombre = l.hijo.nombre
        
        direccion_str = "Sin dirección asignada"
        if l.direccion:
            direccion_str = f"{l.direccion.etiqueta}: {l.direccion.direccion} ({l.direccion.ciudad})"
            
        results.append({
            "id": l.id, "fecha": l.fecha, "estado": l.estado,
            "padre_nombre": padre_nombre, "padre_email": padre_email, "hijo_nombre": hijo_nombre,
            "total_items": total_items, "costo_total": costo_total, "direccion_entrega": direccion_str,
            "items_detalle": items_desc
        })
    return results

@router.get("/", response_model=list[LoncheraRead])
def list_lunchboxes(hijo_id: int | None = None, es_predeterminada: bool | None = None, db: Session = Depends(get_db)):
    return crud.list_(db, hijo_id=hijo_id, es_predeterminada=es_predeterminada)

@router.get("/{lunchbox_id}", response_model=LoncheraRead)
def get_lunchbox(lunchbox_id: int, db: Session = Depends(get_db)):
    obj = crud.get_by_id(db, lunchbox_id)
    if not obj: raise HTTPException(404, "No encontrado")
    return obj

@router.get("/{lunchbox_id}/items", response_model=list[LoncheraItemRead])
def list_lunchbox_items(lunchbox_id: int, db: Session = Depends(get_db)):
    return crud.list_items(db, lunchbox_id)

@router.get("/{lunchbox_id}/detail", response_model=LunchboxDetailFull)
def get_lunchbox_detail(lunchbox_id: int, db: Session = Depends(get_db)):
    data = detail_crud.get_lunchbox_detail_full(db, lunchbox_id)
    if not data: raise HTTPException(404, "No encontrado")
    return data

@router.post("/", response_model=LoncheraRead, status_code=status.HTTP_201_CREATED)
def create_lunchbox(payload: LoncheraCreate, db: Session = Depends(get_db)):
    try: return crud.create(db, payload)
    except ValueError as e: raise HTTPException(400, str(e))

@router.patch("/{lunchbox_id}", response_model=LoncheraRead)
def update_lunchbox(lunchbox_id: int, payload: LoncheraUpdate, db: Session = Depends(get_db)):
    try: return crud.update(db, crud.get_by_id(db, lunchbox_id), payload)
    except Exception: raise HTTPException(404, "Error al actualizar")

@router.post("/{lunchbox_id}/items", status_code=status.HTTP_201_CREATED)
def add_item(lunchbox_id: int, item: LoncheraItemCreate, db: Session = Depends(get_db)):
    try: crud.add_item(db, lunchbox_id, item); return {"ok": True}
    except Exception as e: raise HTTPException(400, str(e))

@router.patch("/{lunchbox_id}/items/{alimento_id}", status_code=status.HTTP_200_OK)
def update_item(lunchbox_id: int, alimento_id: int, payload: LoncheraItemUpdate, db: Session = Depends(get_db)):
    try: crud.update_item(db, lunchbox_id, alimento_id, payload); return {"ok": True}
    except Exception as e: raise HTTPException(400, str(e))

@router.delete("/{lunchbox_id}/items/{alimento_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_item(lunchbox_id: int, alimento_id: int, db: Session = Depends(get_db)):
    crud.remove_item(db, lunchbox_id, alimento_id); return

@router.delete("/{lunchbox_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_lunchbox(lunchbox_id: int, db: Session = Depends(get_db)):
    crud.delete(db, lunchbox_id); return

