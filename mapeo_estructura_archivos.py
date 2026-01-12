#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MAPEO DE ESTRUCTURA DE ARCHIVOS - ALMACEN PINFRA
Documenta la función y estatus de cada componente del sistema
"""

from pathlib import Path
import os

project_root = Path(__file__).parent

structure = {
    "BD_PRINCIPALES": [
        {
            "path": "instance/almacen_pinfra.db",
            "status": "✅ ACTIVA EN PRODUCCIÓN",
            "function": "Base de datos principal del sistema. Contiene todos los datos de órdenes, facturas, inventario, movimientos.",
            "size": "0.53 MB",
            "last_mod": "12/01/2026 11:30:02",
            "tables": 31,
            "records": {
                "ordenes_compra": 12,
                "facturas": 12,
                "productos": 104,
                "movimientos_inventario": 718,
            },
        },
        {
            "path": "almacen_pinfra.db",
            "status": "⚠️ DESACTUALIZADA",
            "function": "Copia antigua de BD (del 09/01/2026). Contiene datos previos a últimas operaciones.",
            "size": "0.58 MB",
            "last_mod": "09/01/2026 20:56:03",
            "tables": 32,
            "records": {
                "ordenes_compra": 9,
                "facturas": 9,
                "productos": 104,
                "movimientos_inventario": 586,
            },
            "action": "REVISAR SI NECESITA CONSOLIDARSE",
        },
        {
            "path": "database/almacen.db",
            "status": "❌ VACÍA",
            "function": "BD apuntada en config.py pero NUNCA USADA. 0 bytes.",
            "size": "0 bytes",
            "last_mod": "10/01/2026 12:04:27",
            "tables": 0,
            "action": "ELIMINAR - CAUSA CONFLICTO DE CONFIGURACIÓN",
        },
    ],
    "BD_RESPALDOS": [
        {
            "path": "backups/almacen_pinfra_COMPLETO_20260108_085029.db",
            "status": "📦 RESPALDO COMPLETO",
            "function": "Respaldo completo del 08/01/2026 08:45:46",
            "size": "0.58 MB",
            "records": {
                "ordenes_compra": 9,
                "movimientos_inventario": 586,
            },
        },
        {
            "path": "backups/almacen_pinfra_RESPALDO_2026-01-07.db",
            "status": "📦 RESPALDO ANTIGUO",
            "function": "Respaldo del 07/01/2026. Más antiguo que el anterior.",
            "size": "0.6 MB",
            "action": "CONSIDERAR ELIMINAR",
        },
    ],
    "CONFIGURACION": [
        {
            "path": "config.py",
            "status": "⚠️ CONFLICTO",
            "function": "Configuración principal de la aplicación Flask",
            "issue": "Apunta a 'database/almacen.db' que está VACÍA",
            "current_line": "DATABASE_PATH = os.path.join(BASE_DIR, 'database', 'almacen.db')",
            "should_be": "DATABASE_PATH = os.path.join(BASE_DIR, 'instance', 'almacen_pinfra.db')",
            "action": "ACTUALIZAR CONFIGURACIÓN",
        },
        {
            "path": ".env (si existe)",
            "status": "⏳ NO CONFIGURADO",
            "function": "Variables de entorno para development/production",
            "recommendation": "Crear .env con DATABASE_URL para flexibilidad",
        },
    ],
    "ARCHIVOS_PYTHON": [
        {
            "path": "app.py",
            "status": "✅ PRINCIPAL",
            "function": "Punto de entrada de la aplicación Flask",
            "imports": "config.py → config.Config",
            "behavior": "Usa configuración que apunta a BD VACÍA",
            "issue": "La aplicación Flask corre, pero ¿de dónde carga los datos?",
        },
        {
            "path": "src/models/__init__.py",
            "status": "✅ MODELOS",
            "function": "Define estructura de datos (ORM - SQLAlchemy)",
            "uses": "db (instancia de SQLAlchemy)",
        },
        {
            "path": "src/config.py (si existe)",
            "status": "❓ CONFUSIÓN",
            "function": "Podría ser configuración alternativa",
            "note": "Hay config.py en raíz y posiblemente src/config.py",
            "action": "VERIFICAR DUPLICIDAD",
        },
    ],
    "SCRIPTS_AUDITORIA": [
        {
            "path": "eliminar_factura.py",
            "created": "12/01/2026",
            "function": "Eliminó factura FAC-20260112-001 que tenía errores",
            "status": "✅ COMPLETADO",
        },
        {
            "path": "habilitar_oc926.py / habilitar_oc926_final.py",
            "created": "12/01/2026",
            "function": "Cambió OC-926 de Completada → Recibida para crear factura",
            "status": "✅ COMPLETADO",
        },
        {
            "path": "finalizar_oc926.py",
            "created": "12/01/2026",
            "function": "Cambió OC-926 de Recibida → Completada después de crear factura",
            "status": "✅ COMPLETADO",
        },
        {
            "path": "verificar_finalizacion.py",
            "created": "12/01/2026",
            "function": "Verificó que OC-926 y FAC-AM154921 estén correctamente asociadas",
            "status": "✅ COMPLETADO",
        },
    ],
}

print("=" * 120)
print("MAPEO DE ESTRUCTURA - ALMACEN PINFRA")
print("=" * 120)
print()
print(f"Proyecto: {project_root}")
print()

# ============================================================================
# SECCIÓN 1: BASES DE DATOS PRINCIPALES
# ============================================================================

print("=" * 120)
print("SECCIÓN 1: BASES DE DATOS PRINCIPALES")
print("=" * 120)
print()

for db in structure["BD_PRINCIPALES"]:
    print(f"[{db['path']}]")
    print(f"  Status: {db['status']}")
    print(f"  Función: {db['function']}")
    print(f"  Tamaño: {db['size']}")
    print(f"  Última modificación: {db['last_mod']}")
    if "tables" in db:
        print(f"  Tablas: {db['tables']}")
    if "records" in db and db["records"]:
        print(f"  Registros:")
        for table, count in db["records"].items():
            print(f"    - {table}: {count}")
    if "action" in db:
        print(f"  ⚠️ ACCIÓN REQUERIDA: {db['action']}")
    print()

# ============================================================================
# SECCIÓN 2: RESPALDOS
# ============================================================================

print("=" * 120)
print("SECCIÓN 2: RESPALDOS")
print("=" * 120)
print()

for backup in structure["BD_RESPALDOS"]:
    print(f"[{backup['path']}]")
    print(f"  Status: {backup['status']}")
    print(f"  Función: {backup['function']}")
    print(f"  Tamaño: {backup['size']}")
    if "action" in backup:
        print(f"  ⚠️ ACCIÓN: {backup['action']}")
    print()

# ============================================================================
# SECCIÓN 3: CONFIGURACIÓN
# ============================================================================

print("=" * 120)
print("SECCIÓN 3: ARCHIVOS DE CONFIGURACIÓN")
print("=" * 120)
print()

for config in structure["CONFIGURACION"]:
    print(f"[{config['path']}]")
    print(f"  Status: {config['status']}")
    print(f"  Función: {config['function']}")
    if "issue" in config:
        print(f"  ❌ PROBLEMA: {config['issue']}")
    if "current_line" in config:
        print(f"  Línea actual: {config['current_line']}")
    if "should_be" in config:
        print(f"  Debería ser: {config['should_be']}")
    if "recommendation" in config:
        print(f"  📋 Recomendación: {config['recommendation']}")
    if "action" in config:
        print(f"  ⚠️ ACCIÓN: {config['action']}")
    print()

# ============================================================================
# SECCIÓN 4: CÓDIGO PYTHON
# ============================================================================

print("=" * 120)
print("SECCIÓN 4: ARCHIVOS PYTHON PRINCIPALES")
print("=" * 120)
print()

for file in structure["ARCHIVOS_PYTHON"]:
    print(f"[{file['path']}]")
    print(f"  Status: {file['status']}")
    print(f"  Función: {file['function']}")
    if "imports" in file:
        print(f"  Importa: {file['imports']}")
    if "uses" in file:
        print(f"  Usa: {file['uses']}")
    if "behavior" in file:
        print(f"  Comportamiento: {file['behavior']}")
    if "issue" in file:
        print(f"  ⚠️ PROBLEMA: {file['issue']}")
    if "action" in file:
        print(f"  ⚠️ ACCIÓN: {file['action']}")
    print()

# ============================================================================
# SECCIÓN 5: SCRIPTS DE AUDITORÍA CREADOS
# ============================================================================

print("=" * 120)
print("SECCIÓN 5: SCRIPTS CREADOS HOY (12/01/2026)")
print("=" * 120)
print()

for script in structure["SCRIPTS_AUDITORIA"]:
    print(f"[{script['path']}]")
    print(f"  Función: {script['function']}")
    print(f"  Status: {script['status']}")
    print()

# ============================================================================
# DIAGRAMA DE FLUJO
# ============================================================================

print("=" * 120)
print("DIAGRAMA DE FLUJO - ¿CÓMO FUNCIONA EL SISTEMA?")
print("=" * 120)
print()

print("ESCENARIO ACTUAL (CON PROBLEMAS):")
print()
print("  config.py")
print("    ↓ apunta a")
print("  database/almacen.db (VACÍA - 0 bytes)")
print("    ↓")
print("  app.py intenta usar")
print("    ↓")
print("  ??? ¿De dónde salen los datos reales?")
print()
print("  Los datos REALES están en:")
print("  instance/almacen_pinfra.db (0.53 MB, 718 movimientos)")
print()

print("SOLUCIÓN PROPUESTA:")
print()
print("  config.py")
print("    ↓ CAMBIAR a")
print("  instance/almacen_pinfra.db (BD PRINCIPAL con DATOS REALES)")
print("    ↓")
print("  app.py usa correctamente")
print("    ↓")
print("  ✅ Sistema funciona correctamente")
print()

print("=" * 120)
print("RESUMEN Y CONCLUSIONES")
print("=" * 120)
print()

print("✅ BD ACTIVA ACTUAL: instance/almacen_pinfra.db")
print("  - Contiene todos los datos correctos")
print("  - Última actualización: 12/01/2026 11:30:02")
print("  - Operaciones completadas:")
print("    • 12 órdenes de compra")
print("    • 12 facturas")
print("    • 104 productos")
print("    • 718 movimientos de inventario")
print()

print("❌ CONFLICTOS CRÍTICOS:")
print("  1. config.py apunta a database/almacen.db (VACÍA)")
print("  2. almacen_pinfra.db en raíz está DESACTUALIZADA")
print("  3. No está claro cuál BD está siendo usada en producción")
print()

print("🔧 ACCIONES INMEDIATAS REQUERIDAS:")
print("  1. ACTUALIZAR config.py para apuntar a instance/almacen_pinfra.db")
print("  2. ELIMINAR database/almacen.db (BD vacía)")
print("  3. EVALUAR almacen_pinfra.db en raíz (decidir si consolidar o eliminar)")
print("  4. DOCUMENTAR en README.md la estructura correcta")
print()
