import os
import sys

# Configurar path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="NutriBox API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"status": "ok", "message": "NutriBox API Running"}

# Importar tu aplicación real
try:
    from main import app as main_app
    # Montar la app real bajo un path
    app.mount("/api", main_app)
    print("✅ Main app montada en /api")
except ImportError as e:
    print(f"⚠️ No se pudo importar main: {e}")
    
    @app.get("/api/")
    def api_fallback():
        return {"status": "main app not available"}
