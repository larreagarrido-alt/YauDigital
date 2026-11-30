@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (set "PY=python") else (set "PY=py -3")
if not exist ".venv\Scripts\python.exe" (
  %PY% -m venv .venv
  if errorlevel 1 goto error
)
".venv\Scripts\python.exe" -c "import sklearn,joblib,pymysql,pypdf" >nul 2>&1
if errorlevel 1 (
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt
  if errorlevel 1 goto error
)
".venv\Scripts\python.exe" app.py --open
if errorlevel 1 goto bd_error
pause
exit /b 0
:error
echo Error de instalacion. Comprueba Python 3.10+ e internet.
pause
exit /b 1

:bd_error
echo Revisa MySQL en XAMPP, la importacion SQL y la configuracion del puerto.
pause
exit /b 1
