#!/usr/bin/env python
"""
Validación Simple pero Completa del Sistema
"""
import sqlite3
from datetime import datetime

db = sqlite3.connect("instance/almacen_pinfra.db")
db.row_factory = sqlite3.Row
cursor = db.cursor()

ERRORES = []
ADVERTENCIAS = []


def error(msg):
    ERRORES.append(msg)
    print(f"❌ {msg}")


def warning(msg):
    ADVERTENCIAS.append(msg)
    print(f"⚠️  {msg}")


def info(msg):
    print(f"ℹ️  {msg}")


print("=" * 70)
print("VALIDACIÓN DEL SISTEMA ALMACÉN-PINFRA - VERSIÓN SIMPLE")
print("=" * 70)
print()

# 1. CONTEO DE REGISTROS
print("📊 1. CONTEO DE REGISTROS")
print("-" * 70)

queries = [
    ("usuarios", "SELECT COUNT(*) as cnt FROM usuarios"),
    ("productos", "SELECT COUNT(*) as cnt FROM productos"),
    ("requisiciones", "SELECT COUNT(*) as cnt FROM requisiciones"),
    ("requisiciones_detalle", "SELECT COUNT(*) as cnt FROM requisiciones_detalle"),
    ("facturas", "SELECT COUNT(*) as cnt FROM facturas"),
    ("ordenes_compra", "SELECT COUNT(*) as cnt FROM ordenes_compra"),
]

for name, query in queries:
    try:
        cursor.execute(query)
        count = cursor.fetchone()["cnt"]
        print(f"   {name:25} : {count:5} registros")
    except Exception as e:
        print(f"   {name:25} : ERROR - {e}")

print()

# 2. INTEGRIDAD DE USUARIOS
print("👥 2. INTEGRIDAD DE USUARIOS")
print("-" * 70)

cursor.execute("SELECT COUNT(*) FROM usuarios")
total = cursor.fetchone()[0]
print(f"   Total usuarios: {total}")

cursor.execute("SELECT username, nombre, activo FROM usuarios ORDER BY username")
for u in cursor.fetchall():
    activo = "✅" if u["activo"] else "❌"
    print(f"     {activo} {u['username']:15} ({u['nombre']})")

print()

# 3. INTEGRIDAD DE PRODUCTOS
print("📦 3. INTEGRIDAD DE PRODUCTOS")
print("-" * 70)

cursor.execute("SELECT COUNT(*) FROM productos WHERE stock_actual < 0")
negat = cursor.fetchone()[0]
if negat > 0:
    error(f"Encontrados {negat} productos con stock negativo")
    cursor.execute(
        "SELECT id, nombre, stock_actual FROM productos WHERE stock_actual < 0"
    )
    for p in cursor.fetchall():
        print(f"     ID {p[0]:3}: {p[1]:30} Stock: {p[2]}")

cursor.execute("SELECT COUNT(*) FROM productos WHERE stock_actual < stock_minimo")
bajo = cursor.fetchone()[0]
if bajo > 0:
    warning(f"Encontrados {bajo} productos bajo stock mínimo")

# Verificar costos
cursor.execute(
    "SELECT COUNT(*) FROM productos WHERE costo_unitario < 0 OR costo_promedio < 0"
)
costos = cursor.fetchone()[0]
if costos > 0:
    error(f"Encontrados {costos} productos con costos negativos")

print(f"   ✅ Validación de productos completada")
print()

# 4. INTEGRIDAD DE REQUISICIONES Y DETALLE
print("📋 4. INTEGRIDAD REFERENCIAS")
print("-" * 70)

# Requisiciones-Detalle
cursor.execute(
    """
    SELECT COUNT(*) FROM requisiciones_detalle rd
    WHERE rd.requisicion_id NOT IN (SELECT id FROM requisiciones)
"""
)
invalid_req = cursor.fetchone()[0]
if invalid_req > 0:
    error(f"Encontrados {invalid_req} detalles con requisicion_id inválido")

cursor.execute(
    """
    SELECT COUNT(*) FROM requisiciones_detalle rd
    WHERE rd.producto_id NOT IN (SELECT id FROM productos)
"""
)
invalid_prod = cursor.fetchone()[0]
if invalid_prod > 0:
    error(f"Encontrados {invalid_prod} detalles con producto_id inválido")

if invalid_req == 0 and invalid_prod == 0:
    print(f"   ✅ Todas las referencias son válidas")

print()

# 5. VALIDACIÓN DE ESTADOS
print("🔄 5. VALIDACIÓN DE ESTADOS")
print("-" * 70)

cursor.execute("SELECT DISTINCT estado FROM requisiciones ORDER BY estado")
estados = [row[0] for row in cursor.fetchall()]
print(f"   Estados de requisiciones: {', '.join(estados) if estados else 'NINGUNO'}")

cursor.execute("SELECT estado, COUNT(*) as cnt FROM requisiciones GROUP BY estado")
for row in cursor.fetchall():
    print(f"     - {row[0]:15} : {row[1]:3} registros")

print()

cursor.execute("SELECT DISTINCT estado FROM facturas ORDER BY estado")
estados_f = [row[0] for row in cursor.fetchall()]
print(f"   Estados de facturas: {', '.join(estados_f) if estados_f else 'NINGUNO'}")

cursor.execute("SELECT estado, COUNT(*) as cnt FROM facturas GROUP BY estado")
for row in cursor.fetchall():
    print(f"     - {row[0]:15} : {row[1]:3} registros")

print()

# RESUMEN FINAL
print("=" * 70)
print("📈 RESUMEN FINAL")
print("=" * 70)

if ERRORES:
    print(f"\n❌ ERRORES ENCONTRADOS: {len(ERRORES)}")
    for e in ERRORES[:5]:
        print(f"   {e}")
    if len(ERRORES) > 5:
        print(f"   ... y {len(ERRORES)-5} más")
else:
    print(f"\n✅ SIN ERRORES CRÍTICOS")

if ADVERTENCIAS:
    print(f"\n⚠️  ADVERTENCIAS: {len(ADVERTENCIAS)}")
    for a in ADVERTENCIAS[:3]:
        print(f"   {a}")
    if len(ADVERTENCIAS) > 3:
        print(f"   ... y {len(ADVERTENCIAS)-3} más")

print()
print("=" * 70)
if not ERRORES:
    print("✅ VALIDACIÓN COMPLETADA - SISTEMA EN ORDEN")
else:
    print(f"❌ VALIDACIÓN COMPLETADA - {len(ERRORES)} ERRORES ENCONTRADOS")
print("=" * 70)

print()
print("🔐 CREDENCIALES DE ADMINISTRADOR:")
print(f"   Usuario: admin")
print(f"   Contraseña: Admin@2026")
print()

db.close()
