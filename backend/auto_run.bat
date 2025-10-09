@echo off
REM auto_run.bat - Automates backend setup on Windows (create venv, install deps, create DB, migrate, run)
pushd %~dp0
cd ..

REM Create venv if missing
if not exist backend\venv\Scripts\activate.bat (
  echo Creating virtualenv...
  python -m venv backend\venv
)

echo Activating virtualenv...
call backend\venv\Scripts\activate.bat

echo Installing requirements...
pip install -r backend\requirements.txt

REM Allow override via env vars or default values
set DB_USER=%DB_USER%
set DB_PASS=%DB_PASS%
set DB_HOST=%DB_HOST%
set DB_PORT=%DB_PORT%
set DB_NAME=%DB_NAME%

echo Ensuring database exists (this requires pymysql and DB server reachable)...
python backend\create_db.py || echo create_db failed - continuing

echo Setting FLASK_APP
set FLASK_APP=backend.app:create_app

echo Running migrations (if any)...
flask db migrate -m "auto"
flask db upgrade

echo Starting Flask on port 5000
flask run --port=5000

pause
popd
