@echo off
REM Script de inicio rápido para Almacén PINFRA v2.0
REM Windows PowerShell / CMD

echo.
echo ╔════════════════════════════════════════════════════════════════╗
echo ║           ALMACÉN PINFRA v2.0 - SETUP INICIAL                ║
echo ╚════════════════════════════════════════════════════════════════╝
echo.

REM Verificar Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERROR: Python no está instalado o no está en PATH
    echo    Descargue Python desde: https://www.python.org
    pause
    exit /b 1
)

echo ✓ Python encontrado
echo.

REM Crear ambiente virtual
if not exist "venv" (
    echo 📦 Creando ambiente virtual...
    python -m venv venv
    if errorlevel 1 (
        echo ❌ Error creando ambiente virtual
        pause
        exit /b 1
    )
    echo ✓ Ambiente virtual creado
) else (
    echo ✓ Ambiente virtual ya existe
)

echo.
echo 🔧 Activando ambiente virtual...
call venv\Scripts\activate.bat

REM Copiar .env
if not exist ".env" (
    echo 📝 Creando archivo .env...
    copy .env.example .env >nul
    echo ✓ Archivo .env creado
)

echo.
echo 📚 Instalando dependencias...
pip install -q -r requirements.txt
if errorlevel 1 (
    echo ❌ Error instalando dependencias
    pause
    exit /b 1
)
echo ✓ Dependencias instaladas

echo.
echo 🗄️  Inicializando base de datos...
python -c "from app import create_app; from database.init_data import init_db_data; app = create_app(); init_db_data(app)"
if errorlevel 1 (
    echo ⚠️  Advertencia: Error en inicialización de BD (puede estar ya inicializada)
) else (
    echo ✓ Base de datos inicializada
)

echo.
echo.
echo ╔════════════════════════════════════════════════════════════════╗
echo ║              ✅ SETUP COMPLETADO EXITOSAMENTE                ║
echo ╠════════════════════════════════════════════════════════════════╣
echo ║                                                                ║
echo ║  🚀 Para iniciar la aplicación, ejecute:                      ║
echo ║                                                                ║
echo ║     python app.py                                              ║
echo ║                                                                ║
echo ║  📊 La aplicación estará disponible en:                        ║
echo ║                                                                ║
echo ║     http://localhost:5000                                      ║
echo ║                                                                ║
echo ║  🔐 Credenciales por defecto:                                 ║
echo ║                                                                ║
echo ║     Usuario: admin                                             ║
echo ║     Contraseña: admin123                                       ║
echo ║                                                                ║
echo ║  👥 Otros usuarios: código en minúsculas (ej: us-01)          ║
echo ║     Contraseña: 123456                                         ║
echo ║                                                                ║
echo ╚════════════════════════════════════════════════════════════════╝
echo.

pause
