📦 Backend (Flask) – Instrucciones de Ejecución
1. Crear base de datos en MariaDB

Asegúrate de tener MariaDB/MySQL ejecutándose localmente. Luego, crea la base de datos desde el cliente de tu elección (CLI, Workbench, etc.):

CREATE DATABASE synapse_example;

2. Clonar el proyecto y acceder a la carpeta del backend
cd "C:\Git Hub\CRUD_TAREAS1\backend"

3. Crear entorno virtual e instalar dependencias
python -m venv venv
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
.\.venv\Scripts\activate
pip install -r requirements.txt

4. Establecer la variable de entorno DATABASE_URL

Ajusta los datos según tus credenciales y puerto. Usa PowerShell o CMD, según tu terminal:

En PowerShell:
$env:DATABASE_URL = "mysql+pymysql://root:123456789@localhost:3307/synapse_example"

En CMD:
set DATABASE_URL=mysql+pymysql://root:123456789@localhost:3307/synapse_example


⚠️ Asegúrate de NO tener espacios en la ruta (como C:\Git Hub). Usa comillas o mueve el proyecto a una ruta sin espacios para evitar errores inesperados.

5. Configurar Flask y ejecutar migraciones
In PowerShell:
$env:FLASK_APP = "app:create_app"
# Nota: si estás usando Python 3.13 puede haber incompatibilidades con versiones antiguas de SQLAlchemy.
# Recomendado: usar Python 3.11 o bien actualizar SQLAlchemy a una versión que soporte 3.13.
# Si prefieres actualizar las dependencias en el entorno actual, ejecuta (después de activar el venv):
#   pip install -U "SQLAlchemy>=2.1.0" alembic
# Después de eso, procede con las migraciones (solo la primera vez):
  # Solo la primera vez
flask db init      
flask db migrate
flask db upgrade

En CMD:
set FLASK_APP=backend.app:create_app
flask db init      REM Solo la primera vez
flask db migrate
flask db upgrade

1. Ejecutar el servidor de desarrollo
flask run --port=5000


Servidor disponible en: http://127.0.0.1:5000

🔐 Ejemplo de uso con autenticación
1. Registrar usuario
curl -X POST -H "Content-Type: application/json" ^
     -d "{\"email\":\"test@example.com\",\"password\":\"secret\",\"name\":\"test\"}" ^
     http://127.0.0.1:5000/auth/register

2. Login para obtener token
curl -X POST -H "Content-Type: application/json" ^
     -d "{\"email\":\"test@example.com\",\"password\":\"secret\"}" ^
     http://127.0.0.1:5000/auth/login


Respuesta esperada:

{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGci...",
  "usuario": {
    "id": 1,
    "email": "test@example.com",
    ...
  }
}

3. Llamar a endpoint protegido
curl -H "Authorization: Bearer <ACCESS_TOKEN>" ^
     http://127.0.0.1:5000/tarea/estadisticas

PowerShell notes (Invoke-RestMethod)
----------------------------------
Si usas PowerShell, el alias `curl` apunta a `Invoke-WebRequest` y la opción `-H` no acepta una cadena como en bash. Usa `Invoke-RestMethod` y pasa las cabeceras como un hashtable. Ejemplos:

# Registrar
$body = @{ email = "test@example.com"; password = "secret"; name = "test" } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:5000/auth/register' -ContentType 'application/json' -Body $body

# Login (guarda token)
$body = @{ email = "test@example.com"; password = "secret" } | ConvertTo-Json
$res = Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:5000/auth/login' -ContentType 'application/json' -Body $body
$res
 $token = $res.access_token

# Llamar /auth/me con el token
Invoke-RestMethod -Method Get -Uri 'http://127.0.0.1:5000/auth/me' -Headers @{ Authorization = "Bearer $token" }

Si prefieres usar la sintaxis de curl tradicional en PowerShell, invoca el ejecutable real `curl.exe` en lugar del alias:

curl.exe -X POST -H "Content-Type: application/json" -d "{\"email\":\"test@example.com\",\"password\":\"secret\"}" http://127.0.0.1:5000/auth/login


✅ Notas adicionales

Si te aparece este error:

El nombre de archivo, el nombre de directorio o la sintaxis de la etiqueta del volumen no son correctos.


Es probable que haya espacios en la ruta o hayas escrito mal la variable de entorno. Asegúrate de que la ruta sea válida o entre comillas si contiene espacios.

Puedes usar Get-ExecutionPolicy -List para revisar si PowerShell está bloqueando scripts.