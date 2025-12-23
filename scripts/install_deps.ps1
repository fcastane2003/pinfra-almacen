# Script para instalar dependencias una a una

Write-Host "╔════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║    Instalando dependencias de ALMACÉN PINFRA v2.0          ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

$packages = @(
    "Flask==3.0.0",
    "Flask-CORS==4.0.0",
    "Werkzeug==3.0.1",
    "Flask-JWT-Extended==4.5.3",
    "bcrypt==4.1.1",
    "Flask-SQLAlchemy==3.1.1",
    "SQLAlchemy==2.0.23",
    "marshmallow==3.20.1",
    "marshmallow-sqlalchemy==0.29.0",
    "reportlab==4.0.9",
    "PyPDF2==3.0.1",
    "openpyxl==3.1.2",
    "python-dotenv==1.0.0",
    "python-dateutil==2.8.2",
    "requests==2.31.0",
    "email-validator==2.1.0.post1"
)

$installed = 0
$failed = 0

foreach ($package in $packages) {
    Write-Host "📦 Instalando: $package" -ForegroundColor Yellow
    
    $output = & pip install $package 2>&1
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "   ✅ OK`n" -ForegroundColor Green
        $installed++
    } else {
        Write-Host "   ❌ Falló`n" -ForegroundColor Red
        $failed++
    }
}

Write-Host ""
Write-Host "╔════════════════════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║  ✅ Instalación completada                                 ║" -ForegroundColor Green
Write-Host "║  📦 Paquetes instalados: $installed/$($packages.Count)                        ║" -ForegroundColor Green
if ($failed -gt 0) {
    Write-Host "║  ⚠️  Fallos: $failed                                            ║" -ForegroundColor Yellow
}
Write-Host "╚════════════════════════════════════════════════════════════╝" -ForegroundColor Green
