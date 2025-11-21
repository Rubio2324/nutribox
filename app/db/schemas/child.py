from pydantic import BaseModel, Field
from datetime import date
from app.db.schemas.common import ORMModel

class HijoCreate(BaseModel):
    nombre: str = Field(min_length=2, max_length=120)
    usuario_id: int
    fecha_nacimiento: date | None = None
    imagen_url: str | None = None

class HijoUpdate(BaseModel):
    nombre: str | None = Field(None, min_length=2, max_length=120)
    fecha_nacimiento: date | None = None
    imagen_url: str | None = None

class HijoRead(ORMModel):
    id: int
    nombre: str
    usuario_id: int
    fecha_nacimiento: date | None = None
    imagen_url: str | None = None
