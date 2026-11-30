@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Primero ejecuta iniciar.bat para instalar dependencias.
 pause
 exit /b 1
)
".venv\Scripts\python.exe" -m ml.train
pause
