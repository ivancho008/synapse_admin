Backend (Flask) instructions
1. Create MariaDB database:
   CREATE DATABASE synapse_example;
2. Edit DATABASE_URL env var if needed, example:
   export DATABASE_URL='mysql+pymysql://root:password@localhost:3306/synapse_example'
3. Create and activate venv, install requirements:
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
4. Initialize DB and run (Linux/macOS):
   export FLASK_APP=backend.app:create_app
   flask db init
   flask db migrate
   flask db upgrade
   flask run --port=5000

On Windows (cmd.exe):
   set FLASK_APP=backend.app:create_app
   REM Activate venv (if using the provided venv):
   venv\Scripts\activate.bat
   pip install -r requirements.txt
   flask db init
   flask db migrate
   flask db upgrade
   flask run --port=5000

Ejemplo de uso con autenticación (obtener token y usar en endpoints protegidos):

# 1) Registrar un usuario (si no existe)
# curl (Git Bash / WSL) ejemplo:
# curl -X POST -H "Content-Type: application/json" -d "{\"email\":\"test@example.com\",\"password\":\"secret\",\"name\":\"test\"}" http://127.0.0.1:5000/auth/register

# 2) Login para obtener token:
# curl -X POST -H "Content-Type: application/json" -d "{\"email\":\"test@example.com\",\"password\":\"secret\"}" http://127.0.0.1:5000/auth/login
# Respuesta: {"access_token":"...", "usuario":{...}}

# 3) Llamar endpoint protegido con header Authorization:
# curl -H "Authorization: Bearer <ACCESS_TOKEN>" http://127.0.0.1:5000/tarea/estadisticas
