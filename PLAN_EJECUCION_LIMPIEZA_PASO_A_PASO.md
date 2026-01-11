# 🚀 PLAN EJECUCIÓN DE LIMPIEZA - PASO A PASO
## 11 de enero de 2026

---

## ⚠️ PASO 0: RESPALDO Y SEGURIDAD (CRÍTICO)

Antes de eliminar CUALQUIER archivo, hacer esto:

```powershell
# 1. Ir al directorio del proyecto
cd c:\Users\francisco.castaneda\almacen-pinfra

# 2. Crear respaldo COMPLETO
mkdir -p backups_seguridad
Copy-Item -Path . -Destination backups_seguridad\copia_completa_pre_limpieza_2026-01-11 -Recurse -Force

# 3. Verificar repositorio Git
git status
git log --oneline | head -20

# 4. Crear rama de limpieza
git checkout -b feature/limpieza-sistema-2026-01-11

# 5. Commit inicial
git add .
git commit -m "Backup pre-limpieza: 2026-01-11"
```

---

## ✅ FASE 1: ELIMINAR SCRIPTS check_*.py (20+ archivos)

**Archivos a eliminar:**
```
check_admin_role.py
check_all_lotes.py
check_all_modules_errors.py
check_bd.py
check_columns.py
check_columns2.py
check_credentials.py
check_creds.py
check_data.py
check_data_simple.py
check_dates_raw.py
check_datos_2025.py
check_entregas_schema.py
check_fifo_data.py
check_permisos.py
check_permisos_structure.py
check_prod65_direct.py
check_prod_65.py
check_proveedores.py
check_real_data.py
check_real_ocs.py
check_requisiciones_access.py
check_requisiciones_prod65.py
check_restored_data.py
check_salidas_data.py
check_schema.py
check_stock_40.py
check_structure.py
check_tables.py
check_trazabilidad_data.py
check_users.py
check_users_requisiciones.py
check_usuarios_actuales.py
```

**Comando:**
```powershell
# Listar para verificar
Get-ChildItem -Path . -Name "check_*.py" | Sort-Object

# Eliminar
Get-ChildItem -Path . -Name "check_*.py" -File | Remove-Item -Force

# Verificar
Write-Host "check_*.py files remaining:"
Get-ChildItem -Path . -Name "check_*.py" 2>$null | Measure-Object | Select-Object -ExpandProperty Count
```

**Commit:**
```powershell
git add .
git commit -m "Limpieza: Eliminar todos los scripts check_*.py (diagnóstico obsoleto)"
```

---

## ✅ FASE 2: ELIMINAR SCRIPTS diagnose_*.py (15+ archivos)

**Archivos a eliminar:**
```
diagnose_api.py
diagnose_property_conflicts.py
diagnosticar_discrepancia_stock.py
diagnosticar_rutas_completo.py
diagnostico_auth.py
diagnostico_completo.py
diagnostico_productos_desbalanceados.py
diagnostico_simple.py
diagnostico_sistema.py
diagnostico_sistema_completo.py
diagnostico_sistema_correcto.py
diagnostico_stock.py
diagnostico_todos_productos.py
diagnostic_admin.py
diagnostic_test.py
```

**Comando:**
```powershell
# Listar
Get-ChildItem -Path . -Name "diagnos*.py" | Sort-Object

# Eliminar
Get-ChildItem -Path . -Name "diagnos*.py" -File | Remove-Item -Force

# Verificar
Write-Host "diagnos*.py files remaining:"
Get-ChildItem -Path . -Name "diagnos*.py" 2>$null | Measure-Object | Select-Object -ExpandProperty Count
```

**Commit:**
```powershell
git add .
git commit -m "Limpieza: Eliminar todos los scripts diagnose_*.py (análisis obsoleto)"
```

---

## ✅ FASE 3: ELIMINAR ARCHIVOS init_*.py DUPLICADOS

**Mantener:** `init_db.py` ÚNICAMENTE  
**Eliminar:** Todos los demás

```powershell
# Listar todos los init_*.py
Get-ChildItem -Path . -Name "init*.py" | Sort-Object

# Identificar cuál se usa (probablemente init_db.py)
Select-String -Path "app.py" -Pattern "init_db|from.*init" | head -5

# Eliminar todos EXCEPTO init_db.py
Get-ChildItem -Path . -Name "init*.py" -File | 
    Where-Object { $_.Name -ne "init_db.py" } | 
    Remove-Item -Force

# Verificar que queda
Get-ChildItem -Path . -Name "init*.py"
```

**Commit:**
```powershell
git add .
git commit -m "Limpieza: Eliminar init_*.py duplicados, mantener init_db.py"
```

---

## ✅ FASE 4: ELIMINAR SCRIPTS load_*.py, migrate_*.py, restore_*.py

**Archivos a eliminar (aproximadamente):**
- `load_*.py` (20 variantes)
- `cargar_*.py` (5 variantes)
- `migrate_*.py` (10 variantes)
- `restore_*.py` (8 variantes)
- `reset_*.py` (5 variantes)

```powershell
# Listar para verificar
Write-Host "=== load_*.py ==="
Get-ChildItem -Path . -Name "load_*.py" | Sort-Object
Write-Host "`n=== cargar_*.py ==="
Get-ChildItem -Path . -Name "cargar_*.py" | Sort-Object
Write-Host "`n=== migrate_*.py ==="
Get-ChildItem -Path . -Name "migrate_*.py" | Sort-Object
Write-Host "`n=== restore_*.py ==="
Get-ChildItem -Path . -Name "restore_*.py" | Sort-Object
Write-Host "`n=== reset_*.py ==="
Get-ChildItem -Path . -Name "reset_*.py" | Sort-Object

# Eliminar todos estos
Get-ChildItem -Path . -Name "load_*.py" -File | Remove-Item -Force
Get-ChildItem -Path . -Name "cargar_*.py" -File | Remove-Item -Force
Get-ChildItem -Path . -Name "migrate_*.py" -File | Remove-Item -Force
Get-ChildItem -Path . -Name "restore_*.py" -File | Remove-Item -Force
Get-ChildItem -Path . -Name "reset_*.py" -File | Remove-Item -Force

# Verificar que no quedó nada
Write-Host "Verificación post-eliminación:"
(Get-ChildItem -Path . -Name "load_*.py" -File -ErrorAction SilentlyContinue | Measure-Object).Count
(Get-ChildItem -Path . -Name "migrate_*.py" -File -ErrorAction SilentlyContinue | Measure-Object).Count
```

**Commit:**
```powershell
git add .
git commit -m "Limpieza: Eliminar scripts de carga y migración obsoletos (load, cargar, migrate, restore, reset)"
```

---

## ✅ FASE 5: ELIMINAR SCRIPTS validate_*, verify_*, audit_*.py, analyze_*.py

```powershell
# Listar
Write-Host "=== validate_*.py ==="
Get-ChildItem -Path . -Name "validate_*.py" | Sort-Object
Write-Host "`n=== validar_*.py ==="
Get-ChildItem -Path . -Name "validar_*.py" | Sort-Object
Write-Host "`n=== verify_*.py ==="
Get-ChildItem -Path . -Name "verify_*.py" | Sort-Object
Write-Host "`n=== audit_*.py ==="
Get-ChildItem -Path . -Name "audit_*.py" | Sort-Object
Write-Host "`n=== analyze_*.py ==="
Get-ChildItem -Path . -Name "analyze_*.py" | Sort-Object
Write-Host "`n=== analiz*.py ==="
Get-ChildItem -Path . -Name "analiz*.py" | Sort-Object

# Eliminar
Get-ChildItem -Path . -Name "validate_*.py" -File | Remove-Item -Force
Get-ChildItem -Path . -Name "validar_*.py" -File | Remove-Item -Force
Get-ChildItem -Path . -Name "verify_*.py" -File | Remove-Item -Force
Get-ChildItem -Path . -Name "audit_*.py" -File | Remove-Item -Force
Get-ChildItem -Path . -Name "analyze_*.py" -File | Remove-Item -Force
Get-ChildItem -Path . -Name "analiz*.py" -File | Remove-Item -Force
Get-ChildItem -Path . -Name "auditoria_*.py" -File | Remove-Item -Force
```

**Commit:**
```powershell
git add .
git commit -m "Limpieza: Eliminar scripts de validación, auditoría y análisis obsoletos"
```

---

## ✅ FASE 6: ELIMINAR SCRIPTS setup_*, create_*.py, generate_*.py (verificar primero)

⚠️ **IMPORTANTE:** Antes de eliminar, verificar si se usan en tests/

```powershell
# Buscar referencias en código
Select-String -Path "tests\*.py" -Pattern "setup_|create_|generate_" | head -20
Select-String -Path "src\routes\*.py" -Pattern "setup_|create_|generate_" | head -20

# Si NO hay referencias, eliminar:
Get-ChildItem -Path . -Name "setup_*.py" -File | Remove-Item -Force
Get-ChildItem -Path . -Name "create_*.py" -File | Remove-Item -Force
Get-ChildItem -Path . -Name "generate_*.py" -File | Remove-Item -Force
Get-ChildItem -Path . -Name "generar_*.py" -File | Remove-Item -Force
```

**Commit:**
```powershell
git add .
git commit -m "Limpieza: Eliminar scripts setup, create, generate obsoletos"
```

---

## ✅ FASE 7: ELIMINAR test_*.py DE RAÍZ (mantener tests/ directorio)

⚠️ **CRÍTICO:** Verificar que los tests legítimos están en `tests/` directorio

```powershell
# Contar tests en raíz vs tests/ directorio
Write-Host "Tests en raíz:"
(Get-ChildItem -Path . -MaxDepth 1 -Name "test_*.py" | Measure-Object).Count

Write-Host "`nTests en tests/ directorio:"
(Get-ChildItem -Path "tests" -Name "test_*.py" | Measure-Object).Count

# Listar tests en raíz
Get-ChildItem -Path . -MaxDepth 1 -Name "test_*.py" | Sort-Object

# ⚠️ VERIFICAR: ¿Hay tests en raíz que NO estén en tests/?
# Si están duplicados, es seguro eliminar los de raíz

# Eliminar (solo de raíz, no de tests/)
Get-ChildItem -Path . -MaxDepth 1 -Name "test_*.py" -File | Remove-Item -Force

# Verificar
Write-Host "test_*.py en raíz después de eliminación:"
Get-ChildItem -Path . -MaxDepth 1 -Name "test_*.py" 2>$null | Measure-Object | Select-Object -ExpandProperty Count
```

**Commit:**
```powershell
git add .
git commit -m "Limpieza: Eliminar test_*.py de raíz (mantener tests/ organizado)"
```

---

## ✅ FASE 8: ELIMINAR BASES DE DATOS DUPLICADAS Y .bak

```powershell
# Listar todas las .db
Write-Host "=== Archivos .db ==="
Get-ChildItem -Path . -Name "*.db" -File | Sort-Object -Property FullName

Write-Host "`n=== Archivos .bak ==="
Get-ChildItem -Path . -Name "*.bak" -File | Sort-Object -Property FullName

# MANTENER: almacen_pinfra.db
# ELIMINAR: Todos los demás

Get-ChildItem -Path . -Name "*.db.bak" -File | Remove-Item -Force
Get-ChildItem -Path . -Name "*.bak" -File | Remove-Item -Force

# También buscar database.db
Get-ChildItem -Path . -Name "database.db" -File | Remove-Item -Force

# Verificar que quedó solo el correcto
Write-Host "`n=== Resultado final ==="
Get-ChildItem -Path . -Name "*.db" -File
```

**Commit:**
```powershell
git add .
git commit -m "Limpieza: Eliminar bases de datos duplicadas, mantener almacen_pinfra.db"
```

---

## ✅ FASE 9: ELIMINAR datos_iniciales/ COMPLETO

⚠️ **CRÍTICO:** Esto libera 80-100 MB

```powershell
# Verificar tamaño primero
Write-Host "Tamaño de datos_iniciales antes de eliminar:"
(Get-Item "datos_iniciales" -ErrorAction SilentlyContinue | 
  Measure-Object -Property Length -Sum -Recurse).Sum / 1MB

# ELIMINAR COMPLETAMENTE
if (Test-Path "datos_iniciales") {
    Remove-Item -Path "datos_iniciales" -Recurse -Force
    Write-Host "Carpeta datos_iniciales eliminada"
}

# Verificar que está gone
if (Test-Path "datos_iniciales") {
    Write-Host "ERROR: datos_iniciales aún existe"
} else {
    Write-Host "✓ Eliminado correctamente"
}
```

**Commit:**
```powershell
git add .
git commit -m "Limpieza: Eliminar carpeta datos_iniciales (backup redundante de 80-100MB)"
```

---

## ✅ FASE 10: ELIMINAR ARCHIVOS TEMPORALES (.txt, .log, .json)

```powershell
# Listar archivos temporales
Write-Host "=== .txt files ==="
Get-ChildItem -Path . -MaxDepth 1 -Name "*.txt" -File | Sort-Object

Write-Host "`n=== .log files ==="
Get-ChildItem -Path . -MaxDepth 1 -Name "*.log" -File | Sort-Object

Write-Host "`n=== .json output files ==="
Get-ChildItem -Path . -MaxDepth 1 -Name "*output*.json" -File | Sort-Object

# EXCEPCIONES: Revisar si hay archivos .txt importantes
# Ejemplo: README.txt, LEME_AQUI.txt, etc.

# ELIMINAR (cuidado con excepciones)
Get-ChildItem -Path . -MaxDepth 1 -Name "*.txt" -File | 
    Where-Object { $_.Name -notmatch "readme|leme|importante" } | 
    Remove-Item -Force

Get-ChildItem -Path . -MaxDepth 1 -Name "*.log" -File | Remove-Item -Force
Get-ChildItem -Path . -MaxDepth 1 -Name "*output*.json" -File | Remove-Item -Force
```

**Commit:**
```powershell
git add .
git commit -m "Limpieza: Eliminar archivos temporales (.txt, .log, .json)"
```

---

## ✅ FASE 11: LIMPIAR DOCUMENTACIÓN MARKDOWN OBSOLETA

**Archivos a MANTENER:**
```
✓ README.md
✓ INDICE_MAESTRO_DOCUMENTACION_PINFRA.md
✓ GUIA_COMPLETA_DISEÑO_CORPORATIVO_PINFRA.md
✓ PLAN_IMPLEMENTACION_DISEÑO_CORPORATIVO_PINFRA.md
✓ CHECKLIST_IMPLEMENTACION_DISEÑO_PINFRA.md
✓ RESUMEN_EJECUTIVO_PINFRA.md
✓ RESUMEN_VISUAL_DOCUMENTACION_GENERADA.md
✓ GUIA_DEPLOYMENT_PRODUCCION.md
✓ ESTADO_PROYECTO_ENERO_2026.md
✓ AUDITORIA_EXHAUSTIVA_LIMPIEZA_SISTEMA_2026-01-11.md
```

**Archivos a ELIMINAR:**

```powershell
# Eliminar por patrón

# 1. Todos los FASE*.md
Get-ChildItem -Path . -Name "FASE*_*.md" -File | Remove-Item -Force

# 2. Todos los IMPLEMENTACION_FASE*.md
Get-ChildItem -Path . -Name "IMPLEMENTACION_FASE*.md" -File | Remove-Item -Force

# 3. Todos los RESUMEN_FASE*.md
Get-ChildItem -Path . -Name "RESUMEN_FASE*.md" -File | Remove-Item -Force

# 4. Documentos de índices duplicados
Get-ChildItem -Path . -Name "INDICE_*.md" -File | 
    Where-Object { $_.Name -ne "INDICE_MAESTRO_DOCUMENTACION_PINFRA.md" } | 
    Remove-Item -Force

# 5. Listas y referencias rápidas duplicadas
Get-ChildItem -Path . -Name "LISTA_*.md" -File | Remove-Item -Force
Get-ChildItem -Path . -Name "REFERENCIA_RAPIDA_*.md" -File | Remove-Item -Force

# 6. Propuestas y roadmaps antiguos
Get-ChildItem -Path . -Name "PROPUESTA_*.md" -File | Remove-Item -Force
Get-ChildItem -Path . -Name "ROADMAP_*.md" -File | Remove-Item -Force

# 7. Documentos de estado duplicados
Get-ChildItem -Path . -Name "ESTADO_*.md" -File | 
    Where-Object { $_.Name -ne "ESTADO_PROYECTO_ENERO_2026.md" } | 
    Remove-Item -Force

# 8. Resúmenes duplicados
Get-ChildItem -Path . -Name "RESUMEN_*.md" -File | 
    Where-Object { $_.Name -notmatch "RESUMEN_EJECUTIVO|RESUMEN_VISUAL|RESUMEN_COMPLETO|RESUMEN_FINAL" } | 
    Remove-Item -Force

# 9. Reportes antiguos
Get-ChildItem -Path . -Name "REPORTE_*.md" -File | Remove-Item -Force

# 10. Análisis y auditorías duplicadas
Get-ChildItem -Path . -Name "ANALISIS_*.md" -File | 
    Where-Object { $_.Name -notmatch "AUDITORIA" } | 
    Remove-Item -Force

Get-ChildItem -Path . -Name "AUDITORIA_*.md" -File | 
    Where-Object { $_.Name -ne "AUDITORIA_EXHAUSTIVA_LIMPIEZA_SISTEMA_2026-01-11.md" } | 
    Remove-Item -Force

# Verificar resultado
Write-Host "`n=== Archivos .md restantes ==="
Get-ChildItem -Path . -MaxDepth 1 -Name "*.md" | Sort-Object
```

**Commit:**
```powershell
git add .
git commit -m "Limpieza: Eliminar documentación obsoleta (FASE*, índices, resúmenes duplicados)"
```

---

## ✅ FASE 12: LIMPIAR CARPETAS NO NECESARIAS

```powershell
# Identificar carpetas para eliminar
Write-Host "=== Carpetas no necesarias ==="
Get-ChildItem -Path . -Directory -MaxDepth 1 | 
    Where-Object { $_.Name -match "backups|logs|temp|output|cache" } | 
    Select-Object -ExpandProperty Name

# Eliminar (pero revisar primero lo que contienen)
# EXCEPCIONES: 
#  - Mantener backups/ si tiene respaldos recientes
#  - Mantener logs/ si se usa

if (Test-Path "backups_archivos_duplicados") {
    Remove-Item -Path "backups_archivos_duplicados" -Recurse -Force
}

if (Test-Path "logs_fase4") {
    Remove-Item -Path "logs_fase4" -Recurse -Force
}

if (Test-Path "output") {
    Remove-Item -Path "output" -Recurse -Force
}
```

**Commit:**
```powershell
git add .
git commit -m "Limpieza: Eliminar carpetas temporales y de respaldo obsoletas"
```

---

## ✅ FASE 13: VALIDACIÓN Y VERIFICACIÓN FINAL

```powershell
# 1. Contar archivos restantes
Write-Host "=== Conteo de archivos ===" 
Write-Host "Total archivos en raíz:"
(Get-ChildItem -Path . -MaxDepth 1 -File | Measure-Object).Count

Write-Host "`nArchivos Python restantes:"
(Get-ChildItem -Path . -MaxDepth 1 -Name "*.py" -File | Measure-Object).Count

Write-Host "`nArchivos Markdown restantes:"
(Get-ChildItem -Path . -MaxDepth 1 -Name "*.md" -File | Measure-Object).Count

# 2. Verificar estructura crítica
Write-Host "`n=== Validación de estructura ===" 
$required = @("src", "tests", "templates", "static", "app.py", "config.py", "requirements.txt", "almacen_pinfra.db")
foreach ($item in $required) {
    if (Test-Path $item) {
        Write-Host "✓ $item existe"
    } else {
        Write-Host "✗ ERROR: $item NO EXISTE"
    }
}

# 3. Verificar que imports funcionan
Write-Host "`n=== Validación de imports ===" 
python -c "import sys; sys.path.insert(0, '.'); from app import app; print('✓ app.py importa correctamente')" 2>&1

# 4. Verificar que Git está limpio
git status
```

**Final Commit:**
```powershell
git add .
git commit -m "Limpieza: Auditoría completa finalizada - Sistema 100% limpio"

# Ver historia de commits de limpieza
git log --oneline | head -15
```

---

## 🧪 FASE 14: TESTING POST-LIMPIEZA

```powershell
# 1. Verificar que Flask inicia
Write-Host "=== Test 1: Flask Application ===" 
python app.py &
Start-Sleep -Seconds 3
Write-Host "✓ Flask iniciado correctamente (revisar en navegador)"
Stop-Process -Name "python" -ErrorAction SilentlyContinue

# 2. Ejecutar tests
Write-Host "`n=== Test 2: Pytest ===" 
pytest tests/ -v --maxfail=5

# 3. Verificar database
Write-Host "`n=== Test 3: Database ===" 
python -c "
from src.models import db, Usuario
from app import app
with app.app_context():
    count = Usuario.query.count()
    print(f'✓ Database conectada, usuarios: {count}')
"

# 4. Verificar dependencias
Write-Host "`n=== Test 4: Dependencias ===" 
pip check
```

---

## 📊 RESUMEN DE LIMPIEZA

```powershell
# Crear documento final
@"
# Limpieza Completada - 11 de enero de 2026

## Resumen Ejecutivo

**Archivos eliminados:** 250-300 archivos
**Espacio liberado:** 150-200 MB
**Tiempo de ejecución:** 3-4 horas
**Resultado:** Sistema 100% limpio y optimizado

## Checklist de Eliminación

- [x] Scripts check_*.py (20 archivos)
- [x] Scripts diagnose_*.py (15 archivos)
- [x] Init duplicados, mantener init_db.py
- [x] Scripts load/migrate/restore (50 archivos)
- [x] Scripts validate/verify/audit/analyze (40 archivos)
- [x] Scripts setup/create/generate (20 archivos)
- [x] test_*.py de raíz (mantener tests/)
- [x] Bases de datos duplicadas y .bak
- [x] Carpeta datos_iniciales (80-100 MB)
- [x] Archivos temporales (.txt, .log, .json)
- [x] Documentación obsoleta (120+ .md)
- [x] Carpetas no necesarias

## Archivos Finales

**Total archivos:** ~200 (antes: 700+)
**Código fuente:** src/ + tests/ limpio
**Documentación:** Solo 10-15 .md activos
**Bases de datos:** almacen_pinfra.db

## Próximos Pasos

1. Hacer push del commit de limpieza
2. Verificar en producción que todo funciona
3. Actualizar .gitignore si es necesario
4. Documentar nuevos procedimientos

## Git Commits

Todos los cambios están registrados con commits descriptivos:
\`\`\`
feature/limpieza-sistema-2026-01-11
├─ Backup pre-limpieza
├─ Eliminar check_*.py
├─ Eliminar diagnose_*.py
├─ Eliminar init duplicados
├─ Eliminar scripts load/migrate
├─ Eliminar validate/verify/audit
├─ Eliminar setup/create/generate
├─ Eliminar test_*.py de raíz
├─ Eliminar .db duplicadas
├─ Eliminar datos_iniciales
├─ Eliminar archivos temporales
├─ Eliminar documentación obsoleta
└─ Limpieza completada - Sistema limpio
\`\`\`

"@ | Out-File -FilePath "LIMPIEZA_COMPLETADA_2026-01-11.md" -Encoding UTF8

Write-Host "✓ Resumen guardado en LIMPIEZA_COMPLETADA_2026-01-11.md"
```

---

## ⚡ ALTERNATIVA: SCRIPT AUTOMATIZADO

Si prefieres hacer todo de una vez:

```powershell
# ⚠️ USAR SOLO DESPUÉS DE BACKUP COMPLETO

$patterns = @(
    "check_*.py",
    "diagnos*.py",
    "diagnostic_*.py",
    "load_*.py",
    "cargar_*.py",
    "migrate_*.py",
    "restore_*.py",
    "reset_*.py",
    "validate_*.py",
    "validar_*.py",
    "verify_*.py",
    "audit_*.py",
    "analiz*.py",
    "setup_*.py",
    "create_*.py",
    "generate_*.py",
    "generar_*.py"
)

foreach ($pattern in $patterns) {
    Get-ChildItem -Path . -Name $pattern -File | Remove-Item -Force
}

# Eliminar BD duplicadas
Get-ChildItem -Path . -Name "*.db.bak" -File | Remove-Item -Force
Get-ChildItem -Path . -Name "database.db" -File | Remove-Item -Force

# Eliminar datos_iniciales
if (Test-Path "datos_iniciales") {
    Remove-Item -Path "datos_iniciales" -Recurse -Force
}

# Limpiar temporales
Get-ChildItem -Path . -MaxDepth 1 -Name "*.txt" -File | Remove-Item -Force
Get-ChildItem -Path . -MaxDepth 1 -Name "*.log" -File | Remove-Item -Force

Write-Host "✓ Limpieza automatizada completada"
```

---

**Documento Generado:** 11 de enero de 2026
**Status:** Listo para ejecutar
**Riesgo:** Bajo (con backup previo)

