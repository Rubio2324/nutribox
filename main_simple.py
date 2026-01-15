import os
print("🔍 Directorio actual:", os.getcwd())
print("📁 Archivos:", [f for f in os.listdir(".") if f.endswith(".py")])

from fastapi import FastAPI

app = FastAPI(title="NutriBox Simple")

@app.get("/")
def root():
    return {"status": "ok", "message": "API funcionando"}

@app.get("/health")
def health():
    return {"status": "healthy"}
