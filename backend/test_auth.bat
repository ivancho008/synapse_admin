@echo off
REM Install requests if missing and run the test_auth script
cd /d %~dp0
if exist venv\Scripts\activate.bat (
  call venv\Scripts\activate.bat
) else (
  echo Virtual environment not found at venv\Scripts\activate.bat
  pause
  exit /b 1
)
python -c "import pkgutil,sys
REM Ensure requests is installed
pip show requests >nul 2>&1 || pip install requests
python scripts\test_auth.py
pause
