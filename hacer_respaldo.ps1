# Script de Respaldo Automatizado - Almacén PINFRA
# Este script crea respaldos de la base de datos y del proyecto completo

param(
    [ValidateSet('db', 'completo', 'ambos')]
    [string]$Tipo = 'ambos',
    
    [string]$Descripcion = 'backup automático'
)

$projectPath = Split-Path -Parent $MyInvocation.MyCommandPath
$backupPath = "$projectPath\backups"
$timestamp = Get-Date -Format "yyyy-MM-dd_HH-mm-ss"

# Crear carpeta de respaldos si no existe
if (-not (Test-Path $backupPath)) {
    New-Item -ItemType Directory -Path $backupPath -Force | Out-Null
}

Write-Host ""
Write-Host "╔════════════════════════════════════════════════════════════╗"
Write-Host "║     SISTEMA DE RESPALDOS - ALMACÉN PINFRA                  ║"
Write-Host "╚════════════════════════════════════════════════════════════╝"
Write-Host ""

# Respaldo de Base de Datos
if ($Tipo -eq 'db' -or $Tipo -eq 'ambos') {
    Write-Host "📦 Respaldando Base de Datos..."
    
    $dbSource = "$projectPath\instance\almacen_pinfra.db"
    $dbBackup = "$backupPath\almacen_pinfra_$timestamp.db"
    
    if (Test-Path $dbSource) {
        Copy-Item -Path $dbSource -Destination $dbBackup -Force
        $size = [math]::Round((Get-Item $dbBackup).Length / 1MB, 2)
        Write-Host "   ✅ Base de datos respaldada: $(Split-Path $dbBackup -Leaf)"
        Write-Host "   📊 Tamaño: $size MB"
        Write-Host ""
    }
    else {
        Write-Host "   ❌ Error: Base de datos no encontrada en $dbSource"
        Write-Host ""
    }
}

# Respaldo Completo Comprimido
if ($Tipo -eq 'completo' -or $Tipo -eq 'ambos') {
    Write-Host "📦 Creando respaldo comprimido del proyecto..."
    
    $zipFile = "$backupPath\almacen-pinfra_$timestamp.zip"
    $exclude = @('__pycache__', '.venv', '.git', '.pytest_cache', '*.pyc', 'backups', '.DS_Store')
    
    try {
        # Crear lista de archivos a incluir
        $files = Get-ChildItem -Path $projectPath -Recurse -ErrorAction SilentlyContinue | 
        Where-Object {
            $fullPath = $_.FullName
            $relativePath = $fullPath -replace [regex]::Escape($projectPath), ''
            $parts = $relativePath.Split([IO.Path]::DirectorySeparatorChar)
                
            # Excluir carpetas y archivos no deseados
            $shouldExclude = $false
            foreach ($excl in $exclude) {
                if ($parts -contains $excl -or $_.Name -like $excl) {
                    $shouldExclude = $true
                    break
                }
            }
            -not $shouldExclude
        }
        
        $files | Compress-Archive -DestinationPath $zipFile -Force -ErrorAction Stop
        
        $size = [math]::Round((Get-Item $zipFile).Length / 1MB, 2)
        Write-Host "   ✅ Respaldo comprimido creado: $(Split-Path $zipFile -Leaf)"
        Write-Host "   📊 Tamaño: $size MB"
        Write-Host ""
    }
    catch {
        Write-Host "   ❌ Error al crear respaldo comprimido: $_"
        Write-Host ""
    }
}

# Mostrar resumen de respaldos disponibles
Write-Host "📋 Respaldos Disponibles (Últimos 5):"
Write-Host ""

$allBackups = Get-ChildItem -Path $backupPath -File -ErrorAction SilentlyContinue | 
Sort-Object LastWriteTime -Descending | 
Select-Object -First 5

if ($allBackups) {
    foreach ($backup in $allBackups) {
        $size = [math]::Round($backup.Length / 1MB, 2)
        $date = $backup.LastWriteTime.ToString('dd/MM/yyyy HH:mm:ss')
        Write-Host "   • $($backup.Name)"
        Write-Host "     Tamaño: $size MB | Fecha: $date"
        Write-Host ""
    }
}
else {
    Write-Host "   ⚠️  No hay respaldos disponibles"
}

Write-Host "═════════════════════════════════════════════════════════════"
Write-Host "📂 Ubicación de respaldos: $backupPath"
Write-Host "═════════════════════════════════════════════════════════════"
Write-Host ""
