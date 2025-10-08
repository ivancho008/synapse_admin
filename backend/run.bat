@echo off
REM Run from repository root to avoid import path issues (prevents backend.backend.app)
REM This script lives in backend\run.bat; it will cd to the parent folder (repo root)
pushd "%~dp0.."
REM Activate virtualenv located under backend\venv
if exist backend\venv\Scripts\activate.bat (
  call backend\venv\Scripts\activate.bat
) else (
  echo Virtual environment not found at backend\venv\Scripts\activate.bat
  echo Create the venv or adjust the path in this script.
  pause
  popd
  exit /b 1
)
set FLASK_APP=backend.app:create_app
echo Applying migrations (if any)...
flask db migrate || echo No new migrations or migrate failed
flask db upgrade || echo Upgrade failed or no change
echo Starting Flask development server on port 5000...
flask run --port=5000
REM keep console open
pause
popd
