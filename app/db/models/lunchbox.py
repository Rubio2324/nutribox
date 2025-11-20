from datetime import date
from sqlalchemy import Integer, String, Float, Date, ForeignKey, UniqueConstraint, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.database import Base

class Lonchera(Base):
    __tablename__ = "loncheras"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    hijo_id: Mapped[int] = mapped_column(ForeignKey("hijos.id"), index=True)
    fecha: Mapped[date] = mapped_column(Date, nullable=False)
    estado: Mapped[str] = mapped_column(String(20), default="Borrador")
    direccion_id: Mapped[int | None] = mapped_column(ForeignKey("direcciones.id"), index=True, nullable=True)
    es_predeterminada: Mapped[bool] = mapped_column(Boolean, default=False)

    # --- RELACIONES (ESTO ES LO QUE FALTABA) ---
    # Relación con los items (alimentos) dentro de la lonchera
    items = relationship("LoncheraAlimento", back_populates="lonchera", cascade="all, delete-orphan")
    
    # Relación con el Hijo (Usuario que recibe) - Usamos ruta completa para evitar errores de importación
    hijo = relationship("app.db.models.core_models.Hijo")
    
    # Relación con la Dirección
    direccion = relationship("app.db.models.address.Direccion")

class LoncheraAlimento(Base):
    __tablename__ = "lonchera_alimento"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    lonchera_id: Mapped[int] = mapped_column(ForeignKey("loncheras.id"), index=True)
    alimento_id: Mapped[int] = mapped_column(ForeignKey("alimentos.id"), index=True)
    cantidad: Mapped[float] = mapped_column(Float, default=1.0)

    # --- RELACIONES ---
    lonchera = relationship("Lonchera", back_populates="items")
    # Relación con el Alimento para poder leer su nombre y costo
    alimento = relationship("app.db.models.alimento.Alimento")

    __table_args__ = (UniqueConstraint("lonchera_id", "alimento_id", name="uq_lonchera_alimento"),)
