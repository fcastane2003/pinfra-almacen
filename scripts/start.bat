@echo off
REM ═══════════════════════════════════════════════════════════════════════════════
REM   ALMACÉN PINFRA v2.0 - SCRIPT DE INICIO
REM ═══════════════════════════════════════════════════════════════════════════════

cls
chcp 65001 >nul

echo.
echo ╔═══════════════════════════════════════════════════════════════════════════════╗
echo ║                                                                               ║
echo ║            ALMACÉN PINFRA v2.0 - INICIANDO APLICACIÓN                        ║
echo ║                                                                               ║
echo ╚═══════════════════════════════════════════════════════════════════════════════╝
echo.

REM Verificar que el ambiente virtual exista
if not exist "venv\" (
    echo ❌ El ambiente virtual no existe
    echo.
    echo Por favor, ejecuta primero:
    echo   .\scripts\setup.bat
    echo.
    pause
    exit /b 1
)

REM Activar el ambiente virtual
call venv\Scripts\activate.bat

REM Inicializar la base de datos si no existe
if not exist "database\almacen.db" (
    echo 🗄️  Inicializando base de datos...
    python init_db.py
    if errorlevel 1 (
        echo ❌ Error inicializando la base de datos
        pause
        exit /b 1
    )
    echo.
)

REM Iniciar la aplicación
echo ✅ Iniciando aplicación...
echo.
echo 🌐 Accede a: http://127.0.0.1:5000
echo 👤 Usuario: admin
echo 🔑 Contraseña: admin123
echo.
echo Presiona CTRL+C para detener la aplicación
echo.

python -c "from app import create_app; app = create_app(); app.run(host='0.0.0.0', port=5000, debug=False)"
