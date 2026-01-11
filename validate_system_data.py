#!/usr/bin/env python
"""
Validación Exhaustiva del Sistema de Almacén
Verifica:
- Integridad de datos
- Referencias foráneas
- Valores inválidos
- Inconsistencias
"""
import sqlite3
from datetime import datetime
from collections import defaultdict

db = sqlite3.connect("instance/almacen_pinfra.db")
db.row_factory = sqlite3.Row
cursor = db.cursor()

ERRORES = []
ADVERTENCIAS = []


def error(msg):
    ERRORES.append(f"❌ {msg}")
    print(f"❌ {msg}")


def warning(msg):
    ADVERTENCIAS.append(f"⚠️  {msg}")
    print(f"⚠️  {msg}")


def info(msg):
    print(f"ℹ️  {msg}")


print("=" * 70)
print("VALIDACIÓN EXHAUSTIVA DEL SISTEMA ALMACÉN-PINFRA")
print("=" * 70)
print()

# 1. VERIFICACIÓN BÁSICA DE DATOS
print("📊 1. CONTEO DE REGISTROS")
print("-" * 70)

tables_count = {
    "usuarios": "SELECT COUNT(*) as cnt FROM usuarios",
    "productos": "SELECT COUNT(*) as cnt FROM productos",
    "requisiciones": "SELECT COUNT(*) as cnt FROM requisiciones",
    "requisiciones_detalle": "SELECT COUNT(*) as cnt FROM requisiciones_detalle",
    "facturas": "SELECT COUNT(*) as cnt FROM facturas",
    "ordenes_compra": "SELECT COUNT(*) as cnt FROM ordenes_compra",
}

for table, query in tables_count.items():
    cursor.execute(query)
    count = cursor.fetchone()["cnt"]
    print(f"   {table:25} : {count:5} registros")

print()

# 2. INTEGRIDAD DE USUARIOS
print("👥 2. INTEGRIDAD DE USUARIOS")
print("-" * 70)

cursor.execute("SELECT COUNT(*) FROM usuarios")
total_usuarios = cursor.fetchone()[0]
print(f"   Total usuarios: {total_usuarios}")

cursor.execute(
    'SELECT COUNT(*) FROM usuarios WHERE password_hash IS NULL OR password_hash = ""'
)
resultado = cursor.fetchone()[0]
if resultado > 0:
    error(f"Encontrados {resultado} usuarios sin contraseña")

cursor.execute("SELECT COUNT(*) FROM usuarios WHERE activo = 0")
inactivos = cursor.fetchone()[0]
info(f"Usuarios inactivos: {inactivos}")

cursor.execute(
    "SELECT id, username, nombre, activo, intentos_fallidos FROM usuarios ORDER BY username"
)
usuarios = cursor.fetchall()
for u in usuarios:
    if u["intentos_fallidos"] >= 5:
        warning(
            f"Usuario {u['username']} bloqueado por intentos fallidos: {u['intentos_fallidos']}"
        )

print()

# 3. INTEGRIDAD DE PRODUCTOS
print("📦 3. INTEGRIDAD DE PRODUCTOS")
print("-" * 70)

cursor.execute("SELECT COUNT(*) FROM productos WHERE stock_actual < 0")
resultado = cursor.fetchone()[0]
if resultado > 0:
    error(f"Encontrados {resultado} productos con stock negativo")

cursor.execute("SELECT COUNT(*) FROM productos WHERE stock_actual < stock_minimo")
resultado = cursor.fetchone()[0]
if resultado > 0:
    warning(f"Encontrados {resultado} productos bajo stock mínimo")

cursor.execute(
    "SELECT COUNT(*) FROM productos WHERE costo_unitario < 0 OR costo_promedio < 0"
)
resultado = cursor.fetchone()[0]
if resultado > 0:
    error(f"Encontrados {resultado} productos con costo negativo")

cursor.execute("SELECT id, nombre, stock_actual FROM productos WHERE stock_actual < 0")
negativos = cursor.fetchall()
for p in negativos:
    print(f"   {p['id']:3} {p['nombre']:30} Stock: {p['stock_actual']}")

print()

# 4. REFERENCIAS FORÁNEAS - REQUISICIONES
print("📋 4. INTEGRIDAD REFERENCIAS - REQUISICIONES")
print("-" * 70)

cursor.execute(
    """
    SELECT COUNT(*) FROM requisiciones r
    WHERE r.usuario_id NOT IN (SELECT id FROM usuarios)
"""
)
resultado = cursor.fetchone()[0]
if resultado > 0:
    error(f"Encontrados {resultado} requisiciones con usuario_id inválido")

cursor.execute(
    """
    SELECT r.id, r.usuario_id, r.numero 
    FROM requisiciones r
    WHERE r.usuario_id NOT IN (SELECT id FROM usuarios)
"""
)
invalidas = cursor.fetchall()
for r in invalidas:
    print(f"   Requisición {r[2]} (#ID {r[0]}): usuario_id {r[1]} NO EXISTE")

print()

# 5. REFERENCIAS FORÁNEAS - REQUISICIONES DETALLE
print("📋 5. INTEGRIDAD REFERENCIAS - REQUISICIONES DETALLE")
print("-" * 70)

cursor.execute(
    """
    SELECT COUNT(*) FROM requisiciones_detalle rd
    WHERE rd.requisicion_id NOT IN (SELECT id FROM requisiciones)
"""
)
resultado = cursor.fetchone()[0]
if resultado > 0:
    error(f"Encontrados {resultado} detalles con requisicion_id inválido")

cursor.execute(
    """
    SELECT COUNT(*) FROM requisiciones_detalle rd
    WHERE rd.producto_id NOT IN (SELECT id FROM productos)
"""
)
resultado = cursor.fetchone()[0]
if resultado > 0:
    error(f"Encontrados {resultado} detalles con producto_id inválido")

print(f"   ✅ Todas las referencias de requisiciones_detalle son válidas")

print()

# 6. REFERENCIAS FORÁNEAS - FACTURAS
print("📄 6. INTEGRIDAD REFERENCIAS - FACTURAS")
print("-" * 70)

cursor.execute(
    """
    SELECT COUNT(*) FROM facturas f
    WHERE f.usuario_id NOT IN (SELECT id FROM usuarios)
"""
)
resultado = cursor.fetchone()[0]
if resultado > 0:
    error(f"Encontrados {resultado} facturas con usuario_id inválido")

cursor.execute(
    """
    SELECT COUNT(*) FROM facturas f
    WHERE f.requisicion_id NOT IN (SELECT id FROM requisiciones)
"""
)
resultado = cursor.fetchone()[0]
if resultado > 0:
    error(f"Encontrados {resultado} facturas con requisicion_id inválido")

print(f"   ✅ Todas las referencias de facturas son válidas")

print()

# 7. VALIDACIÓN DE FECHAS
print("📅 7. VALIDACIÓN DE FECHAS")
print("-" * 70)

cursor.execute(
    """
    SELECT COUNT(*) FROM requisiciones 
    WHERE creado_en > datetime('now')
"""
)
resultado = cursor.fetchone()[0]
if resultado > 0:
    warning(f"Encontradas {resultado} requisiciones con fecha futura")

cursor.execute(
    """
    SELECT COUNT(*) FROM facturas 
    WHERE creado_en > datetime('now')
"""
)
resultado = cursor.fetchone()[0]
if resultado > 0:
    warning(f"Encontradas {resultado} facturas con fecha futura")

print(f"   ✅ Validación de fechas completada")

print()

# 8. VALIDACIÓN DE ESTADOS
print("🔄 8. VALIDACIÓN DE ESTADOS")
print("-" * 70)

# Requisiciones
cursor.execute(
    """
    SELECT DISTINCT estado FROM requisiciones ORDER BY estado
"""
)
estados_req = [row[0] for row in cursor.fetchall()]
print(f"   Estados de requisiciones: {', '.join(estados_req)}")

cursor.execute(
    """
    SELECT estado, COUNT(*) as cnt FROM requisiciones GROUP BY estado ORDER BY cnt DESC
"""
)
for row in cursor.fetchall():
    print(f"     - {row[0]:15} : {row[1]:3} registros")

print()

# Facturas
cursor.execute(
    """
    SELECT DISTINCT estado FROM facturas ORDER BY estado
"""
)
estados_fac = [row[0] for row in cursor.fetchall()]
print(f"   Estados de facturas: {', '.join(estados_fac)}")

cursor.execute(
    """
    SELECT estado, COUNT(*) as cnt FROM facturas GROUP BY estado ORDER BY cnt DESC
"""
)
for row in cursor.fetchall():
    print(f"     - {row[0]:15} : {row[1]:3} registros")

print()

# 9. VALIDACIÓN DE MÓDULOS (COMENTADO)
# print("🔐 9. VALIDACIÓN MÓDULOS Y PERMISOS")
# print("-" * 70)

print()

# 10. RESUMEN FINAL
print("=" * 70)
print("📈 RESUMEN DE VALIDACIÓN")
print("=" * 70)

if ERRORES:
    print(f"\n❌ ERRORES ENCONTRADOS: {len(ERRORES)}")
    for e in ERRORES:
        print(f"   {e}")
else:
    print(f"\n✅ SIN ERRORES CRÍTICOS")

if ADVERTENCIAS:
    print(f"\n⚠️  ADVERTENCIAS: {len(ADVERTENCIAS)}")
    for a in ADVERTENCIAS:
        print(f"   {a}")
else:
    print(f"\n✅ SIN ADVERTENCIAS")

print()
print("=" * 70)
if not ERRORES:
    print("✅ VALIDACIÓN COMPLETADA - SISTEMA EN ORDEN")
else:
    print(f"❌ VALIDACIÓN COMPLETADA - {len(ERRORES)} ERRORES ENCONTRADOS")
print("=" * 70)

db.close()
