# app/db/schemas/menu.py
from pydantic import BaseModel, Field
from app.db.schemas.common import ORMModel
from app.db.schemas.food import AlimentoRead

class MenuItemCreate(BaseModel):
    alimento_id: int
    cantidad: float = Field(1.0, gt=0)

class MenuItemRead(ORMModel):
    id: int
    menu_id: int
    alimento_id: int
    cantidad: float
    alimento: AlimentoRead | None = None

class MenuPredeterminadoCreate(BaseModel):
    nombre: str = Field(min_length=3, max_length=100)
    descripcion: str | None = Field(None, max_length=255)
    imagen_url: str | None = None
    seccion: str = "Recomendados"
    etiqueta: str | None = None # <-- NUEVO
    items: list[MenuItemCreate] = []

class MenuPredeterminadoUpdate(BaseModel):
    nombre: str | None = Field(None, min_length=3, max_length=100)
    descripcion: str | None = Field(None, max_length=255)
    imagen_url: str | None = None
    seccion: str | None = None
    etiqueta: str | None = None # <-- NUEVO

class MenuPredeterminadoRead(ORMModel):
    id: int
    nombre: str
    descripcion: str | None
    imagen_url: str | None
    seccion: str
    etiqueta: str | None # <-- NUEVO
    items: list[MenuItemRead] = []

class MenuPredeterminadoDetail(MenuPredeterminadoRead):
     nutricion_total: dict | None = None
     costo_total: float | None = None
