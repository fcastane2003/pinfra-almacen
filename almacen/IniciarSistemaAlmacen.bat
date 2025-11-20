@echo off
title Sistema de Almacén PINFRA
echo ===============================================
echo    Iniciando Sistema de Almacén PINFRA
echo ===============================================
echo.

set RUTA_HTML=%cd%\almacen.html

echo Verificando archivos necesarios...
if not exist "almacen.html" (
    echo ERROR: No se encuentra almacen.html
    echo Asegúrese de que este archivo esté en la misma carpeta que el script.
    pause
    exit /b 1
)

if not exist "js\app.js" (
    echo ERROR: No se encuentra js\app.js
    echo La aplicación no funcionará correctamente.
    echo.
)

if not exist "vendor\xlsx.full.min.js" (
    echo ADVERTENCIA: No se encuentra xlsx.full.min.js en vendor\
    echo La importación de Excel podría no funcionar correctamente.
    echo.
)

echo Iniciando navegador con permisos de archivos locales...
echo.

:: Intentar con Microsoft Edge primero
where msedge >nul 2>nul
if %errorlevel% equ 0 (
    echo Usando Microsoft Edge...
    start "" msedge.exe --allow-file-access-from-files --disable-web-security "%RUTA_HTML%"
    goto :success
)

:: Si no hay Edge, intentar con Chrome
where chrome >nul 2>nul
if %errorlevel% equ 0 (
    echo Usando Google Chrome...
    start "" chrome.exe --allow-file-access-from-files --disable-web-security "%RUTA_HTML%"
    goto :success
)

:: Si no hay Chrome, usar el navegador por defecto
echo Usando navegador por defecto...
echo NOTA: Algunas funciones podrían no trabajar correctamente sin permisos especiales.
start "" "%RUTA_HTML%"

:success
echo.
echo ===============================================
echo    Sistema iniciado correctamente
echo ===============================================
echo.
echo El sistema de almacén se ha abierto en su navegador.
echo.
echo CARACTERÍSTICAS DISPONIBLES:
echo ✓ Gestión completa de productos
echo ✓ Registro de entradas por facturas
echo ✓ Sistema de requisiciones con workflow
echo ✓ Gestión de solicitantes
echo ✓ Reportes y estadísticas
echo ✓ Backup y restauración de datos
echo ✓ Importación desde Excel
echo.
echo Cierre esta ventana cuando termine de usar el sistema.
pause