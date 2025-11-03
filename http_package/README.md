CRUD_TAREAS — Instrucciones para ejecutar el proyecto

Este repositorio contiene un backend en Flask (Python) y un frontend en React. Este README explica, paso a paso y en Windows (cmd), cómo poner en marcha ambos entornos en desarrollo y algunas notas de solución de problemas.

---
## Requisitos previos

- Git
- Python 3.11+ (o la versión que use el `venv` dentro de `backend/source/Scripts/python.exe`)
- Node.js 16+ (o versión compatible con el frontend)
- npm o yarn

Si usas Windows, el proyecto incluye un entorno virtual (dentro de `backend/source`) y scripts .bat para facilitar la puesta en marcha.

---
## Estructura relevante

- `/backend` — aplicación Flask, modelos, rutas y scripts auxiliares.
	- `app.py` — fábrica de la app y registro de blueprints.
	- `routes/` — rutas (auth, tarea, sala).
	- `models/` — modelos SQLAlchemy.
	- `create_db.py` — script de ayuda para crear la DB (opcional).
	- `auto_run.bat` — script Windows para crear venv, instalar dependencias, ejecutar migraciones y arrancar el servidor.
	- `requirements.txt` — dependencias Python.
- `/frontend` — aplicación React (CRA o similar)
	- `package.json` — dependencias y scripts.

---
## Backend (Flask) — Paso a paso (recomendado para Windows cmd)

A continuación se explican dos formas: automática (usando `auto_run.bat`) y manual (paso a paso) si prefieres controlar cada paso.

### Opción A — Automática (rápida)
1. Abre `cmd.exe` en la raíz del proyecto (donde está este `README.md`).
2. Entra a la carpeta `backend` y ejecuta:

```cmd
cd backend
auto_run.bat
```

3. El script intentará crear/activar el virtualenv (`backend/source`), instalar dependencias y ejecutar migraciones. Al final arrancará el servidor Flask en `http://127.0.0.1:5000`.

Notas: el `auto_run.bat` asume que tienes permisos para crear el virtualenv y que no hay conflictos en el PATH.

### Opción B — Manual (más control)
1. Abre `cmd.exe` en la carpeta `backend`.

2. Crear y activar un entorno virtual (si no quieres usar el provisto):

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

> Si ya existe el entorno en `backend/source`, puedes activarlo con `backend\source\Scripts\activate.bat`.

3. Instalar dependencias:

```cmd
pip install -r requirements.txt
```

4. Configurar variables de entorno (opcionales según tu `backend/config.py`).

Ejemplo mínimo (cmd):

```cmd
set FLASK_APP=backend.app:create_app
set FLASK_ENV=development
set DATABASE_URL=sqlite:///data.db
```

- Si usas PostgreSQL u otra base, define `DATABASE_URL` acorde a la conexión (por ejemplo: `postgresql://user:pass@localhost/dbname`).
- Asegúrate de que en `backend/config.py` se lea `DATABASE_URL` si tu entorno lo requiere.

5. Inicializar la base de datos (si usas SQLite puedes crear el archivo o usar el script):

```cmd
python create_db.py
```

6. Ejecutar migraciones (Flask-Migrate / Alembic):

```cmd
flask db upgrade
```

7. Ejecutar la app en desarrollo:

```cmd
python -m backend.app
```

O si `FLASK_APP` está correctamente configurado, también:

```cmd
flask run --host=127.0.0.1 --port=5000
```

8. Verifica que el backend está arriba visitando `http://127.0.0.1:5000/home`.

---
## Frontend (React) — Paso a paso

1. Abre `cmd.exe` en la carpeta `frontend`.

```cmd
cd frontend
```

2. Instalar dependencias (si no están instaladas):

```cmd
npm install
```

3. Ejecutar en modo desarrollo (servidor de dev):

```cmd
npm start
```

Esto iniciará el servidor dev en `http://localhost:3000` (o el puerto que muestre la consola).

4. Opcional: crear un build de producción

```cmd
npm run build
```

---
## Conexión frontend ↔ backend

- El frontend está configurado para llamar a `http://localhost:5000` (revisa `frontend/src/services/config.js`). Asegúrate de que el backend esté ejecutándose en ese host/puerto.
- Si usas otro host/puerto, actualiza `apiBase` en `frontend/src/services/config.js` y/o habilita CORS en el backend.

---
## Variable de entorno importante (backend)
- SECRET_KEY / JWT secret: revisa `backend/config.py` y establece una clave segura en `FLASK_SECRET` o `SECRET_KEY` según cómo lo haga tu config.
- DATABASE_URL: cadena de conexión a la DB.
- DEBUG_REQUESTS: si la pones en `1` el backend imprimirá logs de las cabeceras Authorization por cada petición (útil para debug).

---
## Troubleshooting común

- Error al instalar requirements (compilación de wheels): instala herramientas de compilación de Windows (Build Tools) o usa versiones binarias de paquetes.
- Error 500 con HTML en el modal de auth: el backend ahora devuelve JSON por defecto para excepciones, pero revisa el log donde ejecutas Flask para la traza. Copia aquí la traza si necesitas ayuda.
- Problemas CORS: asegúrate de que `CORS` en `backend/app.py` permita `http://localhost:3000`.
- Token JWT no enviado por el frontend: verifica `frontend/src/services/api.js` y que `saveToken` haya guardado el token en localStorage.

---
## Comandos rápidos (resumen)

- Backend (auto):
	- `cd backend` then `auto_run.bat`
- Backend (manual):
	- `python -m venv .venv`
	- `.venv\Scripts\activate.bat`
	- `pip install -r requirements.txt`
	- `set FLASK_APP=backend.app:create_app`
	- `flask db upgrade`
	- `flask run`
- Frontend:
	- `cd frontend`
	- `npm install`
	- `npm start`

---
## Notas finales
- Si quieres, puedo:
	- Añadir un script `dev.bat` en la raíz que inicie ambos servicios (con dos terminales separados) para desarrollo en Windows.
	- Documentar variables de entorno exactas en un `.env.example` y agregar `python-dotenv` si lo quieres.

Si deseas que haga cualquiera de esas mejoras, dime cuál y lo implemento.
