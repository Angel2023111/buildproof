@echo off
cd /d "%~dp0backend"
if not exist .env (
  echo Missing backend\.env. Copy .env.example to .env and add GEMINI_API_KEY.
  pause
  exit /b 1
)
if not exist .venv\Scripts\python.exe (
  py -3 -m venv .venv
  if errorlevel 1 goto error
)
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto error
.venv\Scripts\python.exe -m uvicorn app.main:app --reload
exit /b 0
:error
echo Backend setup failed. Check that Python 3 is installed and try again.
pause
