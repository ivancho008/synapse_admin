# Concentration backend

Este archivo contiene instrucciones para crear la base de datos `concentration_app` y ejecutar el backend Flask ligero que expone los endpoints que usa la ventana de Concentración del frontend.

Requisitos
- MySQL o MariaDB disponible localmente
- Python 3.10+ y un entorno virtual

Instalación rápida
1. Crear entorno virtual e instalar dependencias

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements_concentration.txt
```

2. Crear la base de datos y poblarla

Si usas MySQL/MariaDB desde consola:

```sql
SOURCE create_db.sql;
```

3. Crear archivo `.env` en `backend/` con variables de conexión si no usas los valores por defecto:

MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=yourpassword
MYSQL_DB=concentration_app
PORT=5000

4. Ejecutar el backend

```powershell
# desde backend/
.\.venv\Scripts\activate
python concentration_backend.py
```

Endpoints principales
- GET /api/stats
- GET /api/sessions?page=1&per_page=10
- POST /api/sessions
- GET /api/progress/weekly
- GET /api/progress/monthly
- GET /api/techniques/stats
- GET /api/insights
- GET /api/health

Notas
- Por simplicidad el backend usa `user_id = 1` (usuario demo). Puedes extenderlo con autenticación más adelante.
- Si usas Docker o un entorno distinto, ajusta las variables de entorno en `.env` y la conexión MySQL.
