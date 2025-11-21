# 🍱 NutriBox - Plataforma de Gestión de Loncheras Escolares

![NutriBox Banner](https://via.placeholder.com/1200x300?text=NutriBox:+Nutrición+Inteligente+para+Futuros+Brillantes)

> **NutriBox** es una plataforma web Full Stack diseñada para ayudar a los padres a planificar, personalizar y gestionar loncheras escolares saludables.

Este repositorio contiene el código fuente del proyecto (Fase 2), integrando un Backend en **FastAPI** y un Frontend en **Vue 3**.

---

## 🚀 Guía de Instalación Rápida (Windows / PowerShell)

Sigue estos pasos secuenciales para levantar el proyecto desde cero en tu máquina local.

### 1. Prerrequisitos
Asegúrate de tener instalado:
* **Git**: [Descargar](https://git-scm.com/)
* **Python 3.10+**: [Descargar](https://www.python.org/)
* **Node.js 18+**: [Descargar](https://nodejs.org/)

---

### 2. Clonar el Proyecto
Abre tu **PowerShell** y ejecuta:

```powershell
# Clonar la rama específica del proyecto
git clone -b fase2-rubio2 [https://github.com/10jechu/produccion-de-sofware-nutribox.git](https://github.com/10jechu/produccion-de-sofware-nutribox.git)

# Entrar a la carpeta del proyecto
cd produccion-de-sofware-nutribox
----
# # 1. Crear entorno virtual (solo la primera vez)
python -m venv venv

# 2. Activar el entorno virtual
.\venv\Scripts\Activate
-------
### 3. Configurar el Backend (API)

# 1. Crear entorno virtual (solo la primera vez)
python -m venv venv

# 2. Activar el entorno virtual
.\venv\Scripts\Activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Ejecutar migraciones de base de datos (para asegurar estructura)
python scripts/migrate_category.py
python scripts/migrate_child.py

# 5. Crear Usuario Administrador (Opcional)
# Sigue las instrucciones en pantalla para crear un admin
python scripts/create_super_admin.py

# 6. Iniciar el Servidor
uvicorn main:app --reload

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Ejecutar migraciones de base de datos (para asegurar estructura)
python scripts/migrate_category.py
python scripts/migrate_child.py

# 5. Crear Usuario Administrador (Opcional)
# Sigue las instrucciones en pantalla para crear un admin
python scripts/create_super_admin.py

# 6. Iniciar el Servidor
uvicorn main:app --reload

----------------

### 4. Configurar el Frontend (Vue.js)

# 1. Entrar a la carpeta del frontend
cd nutribox-vue-frontend

# 2. Instalar dependencias de Node
npm install

# 3. Iniciar el servidor de desarrollo
npm run dev

------------------
### Estructura del Proyecto

produccion-de-sofware-nutribox/
│
├── app/                     # 🐍 BACKEND (FastAPI)
│   ├── api/                 # Endpoints y Rutas
│   ├── core/                # Configuración y Seguridad
│   ├── crud/                # Operaciones de Base de Datos
│   ├── db/                  # Modelos y Conexión
│   └── main.py              # Archivo principal de ejecución
│
├── nutribox-vue-frontend/   # 🎨 FRONTEND (Vue 3 + Vite)
│   ├── src/
│   │   ├── components/      # Componentes reutilizables (Cards, Layouts)
│   │   ├── views/           # Páginas principales (Dashboard, Login)
│   │   ├── services/        # Conexión con la API (Axios/Fetch)
│   │   └── ...
│   └── index.html
│
├── scripts/                 # 🛠 UTILIDADES
│   ├── create_super_admin.py
│   └── migrate_...py
│
└── requirements.txt         # Lista de dependencias Python

--------------------------------

### 🛠 Tecnologías
Backend: Python, FastAPI, SQLAlchemy, SQLite.

Frontend: JavaScript, Vue.js 3, Bootstrap 5, CSS3.

Herramientas: Vite, Git.

----------------------------------
### ✒️ Autores
Proyecto desarrollado para la asignatura de Producción de Software - Universidad Católica de Colombia.

Julián Steven Leal - Backend & Database

Luis David Rubio Ramírez - Frontend & Integration

Jesús Manuel Vilardi González - QA & Documentation

---------------------------------

### © 2025 NutriBox. Todos los derechos reservados.
