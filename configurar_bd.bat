@echo off
rem Importacion opcional automatica. No borra registros.
setlocal
cd /d "%~dp0"
if "%YAU_DB_PORT%"=="" set "YAU_DB_PORT=3306"
if not exist "C:\xampp\mysql\bin\mysql.exe" (
 echo No se encontro XAMPP en C:\xampp. Importa database\yau_digital_v5.sql desde phpMyAdmin.
 pause
 exit /b 1
)
"C:\xampp\mysql\bin\mysql.exe" -h 127.0.0.1 -P %YAU_DB_PORT% -u root --default-character-set=utf8mb4 < database\yau_digital_v5.sql
if errorlevel 1 (
 echo Error al importar. Inicia MySQL en XAMPP y revisa el puerto y credenciales.
 pause
 exit /b 1
)
echo Base yau_digital_v5 preparada. Ejecuta iniciar.bat.
pause
