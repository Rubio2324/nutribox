from pydantic import BaseModel, Field
from typing import Literal
from app.db.schemas.common import ORMModel

# Definimos las categorías permitidas
CategoriasAlimentos = Literal["Granos", "Verduras", "Frutas", "Lácteos", "Proteínas", "Grasas", "Otros"]

class AlimentoCreate(BaseModel):
    nombre: str = Field(min_length=2, max_length=120)
    kcal: float = Field(ge=0)
    proteinas: float = Field(ge=0)
    carbos: float = Field(ge=0)
    costo: float = Field(ge=0, default=0.0)
    imagen_url: str | None = None
    categoria: CategoriasAlimentos = "Otros" # <-- NUEVO
    
class AlimentoUpdate(BaseModel):
    nombre: str | None = Field(None, min_length=2, max_length=120)
    kcal: float | None = Field(None, ge=0)
    proteinas: float | None = Field(None, ge=0)
    carbos: float | None = Field(None, ge=0)
    costo: float | None = Field(None, ge=0)
    imagen_url: str | None = None
    categoria: CategoriasAlimentos | None = None # <-- NUEVO
    activo: bool | None = None

class AlimentoRead(ORMModel):
    id: int
    nombre: str
    kcal: float
    proteinas: float
    carbos: float
    costo: float
    imagen_url: str | None
    categoria: str # <-- NUEVO
    activo: bool
