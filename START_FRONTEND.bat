@echo off
cd /d "%~dp0frontend"
if not exist node_modules (
  npm.cmd install
  if errorlevel 1 goto error
)
npm.cmd run dev
exit /b 0
:error
echo Frontend setup failed. Check that Node.js and npm are installed.
pause
