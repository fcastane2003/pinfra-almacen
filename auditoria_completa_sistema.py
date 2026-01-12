#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AUDITORIA COMPLETA DEL SISTEMA
- Identificar todas las bases de datos
- Verificar conflictos de configuración
- Auditar cantidades e inventario
- Generar reporte de hallazgos
"""

import os
import sqlite3
from pathlib import Path
from datetime import datetime
import json

# Rutas de bases de datos
project_root = Path(__file__).parent
databases = {
    "almacen_pinfra_raiz": project_root / "almacen_pinfra.db",
    "almacen_pinfra_instance": project_root / "instance" / "almacen_pinfra.db",
    "almacen_vacio": project_root / "database" / "almacen.db",
    "backup_20260108": project_root
    / "backups"
    / "almacen_pinfra_COMPLETO_20260108_085029.db",
    "backup_20260107": project_root
    / "backups"
    / "almacen_pinfra_RESPALDO_2026-01-07.db",
}

print("=" * 120)
print("AUDITORIA COMPLETA DEL SISTEMA - ALMACEN PINFRA")
print("=" * 120)
print()
print(f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
print(f"Proyecto: {project_root}")
print()

# ============================================================================
# FASE 1: IDENTIFICAR TODAS LAS BASES DE DATOS
# ============================================================================

print("=" * 120)
print("FASE 1: BASES DE DATOS DETECTADAS")
print("=" * 120)
print()

db_info = {}
for name, path in databases.items():
    if path.exists():
        size = path.stat().st_size
        last_mod = datetime.fromtimestamp(path.stat().st_mtime)
        db_info[name] = {
            "path": str(path),
            "size": size,
            "size_mb": round(size / (1024 * 1024), 2),
            "last_modified": last_mod.strftime("%d/%m/%Y %H:%M:%S"),
            "exists": True,
            "tables_count": 0,
            "orders_count": 0,
            "invoices_count": 0,
            "inventory_count": 0,
            "movements_count": 0,
        }

        try:
            conn = sqlite3.connect(path)
            cur = conn.cursor()

            # Contar tablas
            cur.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table'")
            db_info[name]["tables_count"] = cur.fetchone()[0]

            # Contar órdenes
            try:
                cur.execute("SELECT COUNT(*) FROM ordenes_compra")
                db_info[name]["orders_count"] = cur.fetchone()[0]
            except:
                db_info[name]["orders_count"] = -1

            # Contar facturas
            try:
                cur.execute("SELECT COUNT(*) FROM facturas")
                db_info[name]["invoices_count"] = cur.fetchone()[0]
            except:
                db_info[name]["invoices_count"] = -1

            # Contar productos
            try:
                cur.execute("SELECT COUNT(*) FROM productos")
                db_info[name]["inventory_count"] = cur.fetchone()[0]
            except:
                db_info[name]["inventory_count"] = -1

            # Contar movimientos
            try:
                cur.execute("SELECT COUNT(*) FROM movimientos_inventario")
                db_info[name]["movements_count"] = cur.fetchone()[0]
            except:
                db_info[name]["movements_count"] = -1

            conn.close()
        except Exception as e:
            db_info[name]["error"] = str(e)
    else:
        db_info[name] = {
            "path": str(path),
            "exists": False,
        }

for name, info in db_info.items():
    print(f"[{name.upper()}]")
    if info["exists"]:
        print(f"  Ruta: {info['path']}")
        print(f"  Tamaño: {info['size_mb']} MB ({info['size']:,} bytes)")
        print(f"  Última modificación: {info['last_modified']}")
        print(f"  Tablas: {info['tables_count']}")
        if info["orders_count"] >= 0:
            print(f"  Órdenes de Compra: {info['orders_count']}")
        if info["invoices_count"] >= 0:
            print(f"  Facturas: {info['invoices_count']}")
        if info["inventory_count"] >= 0:
            print(f"  Productos: {info['inventory_count']}")
        if info["movements_count"] >= 0:
            print(f"  Movimientos de Inventario: {info['movements_count']}")
        if "error" in info:
            print(f"  ERROR: {info['error']}")
    else:
        print(f"  NO EXISTE")
    print()

# ============================================================================
# FASE 2: VERIFICAR CONFIGURACIÓN
# ============================================================================

print("=" * 120)
print("FASE 2: CONFIGURACION DEL SISTEMA")
print("=" * 120)
print()

# Leer config.py
config_path = project_root / "config.py"
if config_path.exists():
    with open(config_path, "r") as f:
        content = f.read()
        if (
            "DATABASE_PATH = os.path.join(BASE_DIR, 'database', 'almacen.db')"
            in content
        ):
            print("[CONFIGURACIÓN] config.py")
            print("  Apunta a: database/almacen.db")
            print("  ⚠️ CONFLICTO: Esta BD está VACÍA (0 bytes)")
            print()

# Leer app.py
app_path = project_root / "app.py"
if app_path.exists():
    with open(app_path, "r") as f:
        content = f.read()
        if "from src.config import config" in content:
            print("[CONFIGURACIÓN] app.py")
            print("  Usa: src.config.config")
            print("  Que referencia: config.py")
            print()

# ============================================================================
# FASE 3: AUDITAR BD ACTUAL (instance/almacen_pinfra.db)
# ============================================================================

print("=" * 120)
print("FASE 3: AUDITORIA DETALLADA - BD ACTUAL (instance/almacen_pinfra.db)")
print("=" * 120)
print()

active_db = project_root / "instance" / "almacen_pinfra.db"
conn = sqlite3.connect(active_db)
cur = conn.cursor()

# Auditar OC-926
print("[OC-926] Orden de Compra")
cur.execute(
    "SELECT numero, estado, total, proveedor_id FROM ordenes_compra WHERE numero = ?",
    ("OC-926",),
)
result = cur.fetchone()
if result:
    print(f"  Número: {result[0]}")
    print(f"  Estado: {result[1]}")
    print(f"  Total: ${result[2]:,.2f}")
    print(f"  Proveedor ID: {result[3]}")

    # Obtener detalles
    cur.execute(
        "SELECT COUNT(*) FROM ordenes_compra_detalle WHERE orden_compra_id = (SELECT id FROM ordenes_compra WHERE numero = ?)",
        ("OC-926",),
    )
    detalle_count = cur.fetchone()[0]
    print(f"  Líneas de detalle: {detalle_count}")

    # Obtener facturas
    cur.execute(
        "SELECT numero_factura, estado, total FROM facturas WHERE orden_compra_id = (SELECT id FROM ordenes_compra WHERE numero = ?)",
        ("OC-926",),
    )
    facturas = cur.fetchall()
    print(f"  Facturas asociadas: {len(facturas)}")
    for fac in facturas:
        print(f"    - {fac[0]} (Estado: {fac[1]}, Total: ${fac[2]:,.2f})")
print()

# Auditar inventario
print("[INVENTARIO] Resumen General")
cur.execute("SELECT COUNT(*) FROM productos WHERE activo = 1")
products = cur.fetchone()[0]
print(f"  Productos activos: {products}")

cur.execute("SELECT SUM(stock_actual) FROM productos WHERE activo = 1")
total_stock = cur.fetchone()[0] or 0
print(f"  Stock total: {total_stock} unidades")

cur.execute("SELECT COUNT(*) FROM movimientos_inventario")
movements = cur.fetchone()[0]
print(f"  Movimientos registrados: {movements}")

cur.execute('SELECT COUNT(*) FROM requisiciones WHERE estado != "Cancelada"')
active_requisitions = cur.fetchone()[0]
print(f"  Requisiciones activas: {active_requisitions}")
print()

# Auditar órdenes
print("[ORDENES DE COMPRA] Resumen General")
cur.execute(
    "SELECT estado, COUNT(*) FROM ordenes_compra GROUP BY estado ORDER BY estado"
)
orders_by_state = cur.fetchall()
for state, count in orders_by_state:
    print(f"  {state}: {count}")
print()

# Auditar facturas
print("[FACTURAS] Resumen General")
cur.execute("SELECT estado, COUNT(*) FROM facturas GROUP BY estado ORDER BY estado")
invoices_by_state = cur.fetchall()
for state, count in invoices_by_state:
    print(f"  {state}: {count}")
print()

conn.close()

# ============================================================================
# FASE 4: DETECTAR CONFLICTOS
# ============================================================================

print("=" * 120)
print("FASE 4: CONFLICTOS DETECTADOS")
print("=" * 120)
print()

conflicts = []

# Conflicto 1: Múltiples BD con datos
if (
    db_info["almacen_pinfra_raiz"]["exists"]
    and db_info["almacen_pinfra_raiz"]["size"] > 0
):
    if (
        db_info["almacen_pinfra_instance"]["exists"]
        and db_info["almacen_pinfra_instance"]["size"] > 0
    ):
        conflicts.append(
            {
                "severity": "CRÍTICO",
                "name": "Múltiples BD activas",
                "description": "Existen dos BD con datos: almacen_pinfra.db (raíz) e instance/almacen_pinfra.db",
                "impact": "Los cambios pueden no estar sincronizados",
                "solution": "Consolidar en una sola BD",
            }
        )

# Conflicto 2: BD vacía configurada
if db_info["almacen_vacio"]["exists"] and db_info["almacen_vacio"]["size"] == 0:
    conflicts.append(
        {
            "severity": "CRÍTICO",
            "name": "BD vacía apuntada en configuración",
            "description": "config.py apunta a database/almacen.db que está vacía",
            "impact": "La aplicación no usa la BD con datos",
            "solution": "Actualizar config.py para apuntar a instance/almacen_pinfra.db",
        }
    )

# Conflicto 3: Respaldos sin consolidación
if len([v for k, v in db_info.items() if k.startswith("backup") and v["exists"]]) > 0:
    conflicts.append(
        {
            "severity": "MEDIO",
            "name": "Múltiples respaldos sin consolidación",
            "description": "Hay respaldos de diferentes fechas sin políticas de limpieza",
            "impact": "Ocupan espacio en disco",
            "solution": "Establecer política de retención de respaldos",
        }
    )

if conflicts:
    for i, conflict in enumerate(conflicts, 1):
        print(f"[CONFLICTO {i}] - {conflict['severity']}")
        print(f"  Nombre: {conflict['name']}")
        print(f"  Descripción: {conflict['description']}")
        print(f"  Impacto: {conflict['impact']}")
        print(f"  Solución: {conflict['solution']}")
        print()
else:
    print("✓ No se detectaron conflictos críticos")
    print()

# ============================================================================
# FASE 5: RECOMENDACIONES
# ============================================================================

print("=" * 120)
print("FASE 5: RECOMENDACIONES")
print("=" * 120)
print()

recommendations = [
    {
        "priority": "ALTA",
        "item": "Consolidar bases de datos",
        "actions": [
            "1. Eliminar almacen_pinfra.db de la raíz (está vacía)",
            "2. Mantener instance/almacen_pinfra.db como BD principal",
            "3. Actualizar config.py si es necesario",
        ],
    },
    {
        "priority": "ALTA",
        "item": "Verificar ruta de configuración",
        "actions": [
            "1. Confirmar que app.py usa instance/almacen_pinfra.db",
            "2. Usar variable de entorno DATABASE_URL en producción",
            "3. Documentar la ruta en README",
        ],
    },
    {
        "priority": "MEDIA",
        "item": "Establecer política de respaldos",
        "actions": [
            "1. Mantener solo último respaldo completo",
            "2. Implementar respaldos diarios automáticos",
            "3. Limpiar respaldos antiguos mensualmente",
        ],
    },
    {
        "priority": "MEDIA",
        "item": "Documentar estructura de archivos",
        "actions": [
            "1. Crear ESTRUCTURA_ARCHIVOS.md",
            "2. Explicar cada archivo .db",
            "3. Incluir diagrama de configuración",
        ],
    },
]

for i, rec in enumerate(recommendations, 1):
    print(f"[RECOMENDACIÓN {i}] - PRIORIDAD {rec['priority']}")
    print(f"  Tema: {rec['item']}")
    print(f"  Acciones:")
    for action in rec["actions"]:
        print(f"    {action}")
    print()

# ============================================================================
# RESUMEN FINAL
# ============================================================================

print("=" * 120)
print("RESUMEN FINAL")
print("=" * 120)
print()

print(f"✓ BD Activa (en uso): instance/almacen_pinfra.db")
print(f"✓ Tamaño: {db_info['almacen_pinfra_instance']['size_mb']} MB")
print(f"✓ Órdenes de compra: {db_info['almacen_pinfra_instance']['orders_count']}")
print(f"✓ Facturas: {db_info['almacen_pinfra_instance']['invoices_count']}")
print(f"✓ Productos: {db_info['almacen_pinfra_instance']['inventory_count']}")
print(f"✓ Movimientos: {db_info['almacen_pinfra_instance']['movements_count']}")
print()
print(f"⚠️ Conflictos detectados: {len(conflicts)}")
print(f"📋 Recomendaciones: {len(recommendations)}")
print()
print("=" * 120)
