# Script para ejecutar manual testing
Write-Host "Iniciando servidor Flask..." -ForegroundColor Cyan
Start-Process -NoNewWindow -FilePath python -ArgumentList "app.py" -WorkingDirectory "c:\Users\francisco.castaneda\almacen-pinfra"

# Esperar a que el servidor esté listo
Write-Host "Esperando que el servidor esté listo..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

# Ejecutar manual testing
Write-Host "Ejecutando manual testing..." -ForegroundColor Cyan
cd "c:\Users\francisco.castaneda\almacen-pinfra"
python manual_testing.py

# Pausa para ver los resultados
Write-Host "Presione una tecla para continuar..." -ForegroundColor Green
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
