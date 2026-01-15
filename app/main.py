import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.db.database import Base, engine

import app.db.models

Base.metadata.create_all(bind=engine)

tags_metadata = [
    {"name": "auth", "description": "1️⃣ Registro e inicio de sesion"},
    {"name": "users", "description": "2️⃣ Gestion de perfil de usuario"},
    {"name": "children", "description": "3️⃣ Gestion de hijos"},
    {"name": "addresses", "description": "4️⃣ Direcciones de envio"},
    {"name": "restrictions", "description": "5️⃣ Restricciones alimentarias"},
    {"name": "foods", "description": "6️⃣ Catalogo de alimentos"},
    {"name": "lunchboxes", "description": "7️⃣ Loncheras escolares"},
    {"name": "menus_predeterminados", "description": "8️⃣ Menús Predeterminados (Admin)"},
]

app = FastAPI(
    title="NutriBox API",
    description="Plataforma para gestion de loncheras escolares - FASE 2",
    version="2.0.0",
    openapi_tags=tags_metadata
)

# --- CONFIGURACIÓN CORS INTELIGENTE ---
# 1. Orígenes base (Siempre permitidos para desarrollo y tu prod actual)
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://nutribox-web.onrender.com"
]

# 2. Orígenes Dinámicos desde Variables de Entorno (Para Azure, AWS, etc.)
# El servidor busca una variable llamada ALLOWED_ORIGINS que tenga las urls separadas por coma
# Ejemplo en Azure: ALLOWED_ORIGINS="https://mi-nutribox.azurewebsites.net,https://otro-dominio.com"
env_origins = os.getenv("ALLOWED_ORIGINS")
if env_origins:
    new_origins = [origin.strip() for origin in env_origins.split(",")]
    origins.extend(new_origins)
    print(f"🚀 CORS actualizados con: {new_origins}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", tags=["health"])
def health():
    return {"status": "ok", "env": settings.ENV, "app": "NutriBox API v2.0"}

from app.api.v1.routes import api_router
app.include_router(api_router)
