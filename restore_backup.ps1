# Script de Restauración de Base de Datos
# Uso: .\restore_backup.ps1

Write-Host "╔════════════════════════════════════════════════════════════╗"
Write-Host "║   RESTAURACIÓN DE RESPALDO DE BASE DE DATOS               ║"
Write-Host "║   Almacén System - 2026                                   ║"
Write-Host "╚════════════════════════════════════════════════════════════╝"
Write-Host ""

# Validar que exista el respaldo
$BackupFile = ".\backups\almacen_pinfra_RESPALDO_2026-01-07.db"
if (-not (Test-Path $BackupFile)) {
    Write-Host "❌ ERROR: Archivo de respaldo no encontrado en: $BackupFile"
    exit 1
}

Write-Host "✓ Respaldo encontrado: $BackupFile"
Write-Host "  Tamaño: $(((Get-Item $BackupFile).Length/1KB).ToString('N0')) KB"
Write-Host ""

# Detener servidor si está corriendo
Write-Host "⏸ Deteniendo servidor..."
Get-Process -Name python -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -like "*app.py*" } | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep 2
Write-Host "✓ Servidor detenido"
Write-Host ""

# Restaurar el respaldo
Write-Host "📂 Restaurando base de datos..."
Copy-Item -Path $BackupFile -Destination ".\instance\almacen_pinfra.db" -Force

if (Test-Path ".\instance\almacen_pinfra.db") {
    $dbSize = (Get-Item ".\instance\almacen_pinfra.db").Length / 1KB
    Write-Host "✓ Base de datos restaurada"
    Write-Host "  Archivo: .\instance\almacen_pinfra.db"
    Write-Host "  Tamaño: $($dbSize.ToString('N0')) KB"
    Write-Host ""
    
    # Verificar datos
    Write-Host "📊 Verificando datos..."
    $count = python -c @"
from app import app, db
from src.models.requisicion import Requisicion
from src.models.orden_compra import OrdenCompra
from src.models.factura import Factura
from src.models.producto import Producto
from src.models.usuario import Usuario

with app.app_context():
    req = Requisicion.query.count()
    ocs = OrdenCompra.query.count()
    fac = Factura.query.count()
    prod = Producto.query.count()
    user = Usuario.query.count()
    
    print(f'req:{req} ocs:{ocs} fac:{fac} prod:{prod} user:{user}')
"@ 2>$null
    
    if ($count) {
        $data = $count -split ':'
        Write-Host "  ✓ Requisiciones: $($data[1].Split()[0])"
        Write-Host "  ✓ Órdenes Compra: $($data[2].Split()[0])"
        Write-Host "  ✓ Facturas: $($data[3].Split()[0])"
        Write-Host "  ✓ Productos: $($data[4].Split()[0])"
        Write-Host "  ✓ Usuarios: $($data[5].Split()[0])"
    }
    Write-Host ""
    Write-Host "✅ RESTAURACIÓN COMPLETADA EXITOSAMENTE"
    Write-Host ""
    Write-Host "Para reiniciar el servidor ejecuta: python app.py"
}
else {
    Write-Host "❌ ERROR: No se pudo restaurar la base de datos"
    exit 1
}
