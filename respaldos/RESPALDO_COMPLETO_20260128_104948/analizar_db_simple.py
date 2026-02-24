#!/usr/bin/env python3
"""
Script simple para análisis de datos - sin cargar la app
"""

import sys

sys.path.insert(0, "c:\\Users\\francisco.castaneda\\almacen-pinfra")

import sqlite3

DB_PATH = "c:\\Users\\francisco.castaneda\\almacen-pinfra\\almacen_pinfra.db"


def ejecutar_query(query):
    """Ejecuta una query y retorna los resultados"""
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(query)
        return cursor.fetchall()
    finally:
        conn.close()


print("=" * 80)
print("ANÁLISIS DE DATOS - BASE DE DATOS ALMACÉN")
print("=" * 80)

# 1. PRODUCTOS
print("\n1️⃣  PRODUCTOS ACTIVOS")
print("-" * 80)
query = "SELECT COUNT(*) as total FROM producto WHERE activo = 1"
result = ejecutar_query(query)[0]
print(f"   Productos activos: {result['total']}")

query = """
SELECT 
    COUNT(*) as total,
    SUM(stock_actual * COALESCE(costo_unitario, precio_unitario, 0)) as valor_inventario
FROM producto 
WHERE activo = 1
"""
result = ejecutar_query(query)[0]
print(f"   Total: {result['total']}")
print(f"   Valor Inventario: ${result['valor_inventario']:,.2f}")

# 2. STOCK BAJO
print("\n2️⃣  PRODUCTOS CON STOCK BAJO")
print("-" * 80)
query = """
SELECT COUNT(*) as total
FROM producto
WHERE stock_actual < stock_minimo
"""
result = ejecutar_query(query)[0]
print(f"   Con stock bajo: {result['total']}")

# 3. ÓRDENES DE COMPRA
print("\n3️⃣  ÓRDENES DE COMPRA")
print("-" * 80)
query = (
    "SELECT COUNT(*) as total, SUM(total) as total_valor FROM orden WHERE activo = 1"
)
result = ejecutar_query(query)[0]
print(f"   Órdenes: {result['total']}")
print(f"   Valor (sin IVA): ${result['total_valor'] or 0:,.2f}")
print(f"   Valor (con IVA): ${(result['total_valor'] or 0) * 1.16:,.2f}")

# 4. FACTURAS
print("\n4️⃣  FACTURAS")
print("-" * 80)
query = """
SELECT 
    COUNT(*) as total,
    SUM(COALESCE(total_con_iva, total * 1.16)) as total_valor
FROM factura
WHERE activo = 1
"""
result = ejecutar_query(query)[0]
print(f"   Facturas: {result['total']}")
print(f"   Valor (con IVA): ${result['total_valor'] or 0:,.2f}")

# 5. REQUISICIONES
print("\n5️⃣  REQUISICIONES")
print("-" * 80)
query = """
SELECT 
    COUNT(*) as total,
    SUM(total) as total_valor
FROM requisicion
WHERE activo = 1
"""
result = ejecutar_query(query)[0]
print(f"   Total Requisiciones: {result['total']}")
print(f"   Valor Total: ${result['total_valor'] or 0:,.2f}")

# 6. REQUISICIONES POR ESTADO
print("\n6️⃣  REQUISICIONES POR ESTADO")
print("-" * 80)
query = """
SELECT estado, COUNT(*) as cantidad, SUM(total) as valor
FROM requisicion
WHERE activo = 1
GROUP BY estado
ORDER BY cantidad DESC
"""
results = ejecutar_query(query)
for row in results:
    print(
        f"   {row['estado']:12} : {row['cantidad']:3} requisiciones | Valor: ${row['valor']:,.2f}"
    )

# 7. REQUISICIONES ENTREGADAS vs RECIBIDAS
print("\n7️⃣  ANÁLISIS PUNTOS 7 y 8")
print("-" * 80)

# Punto 7 - Entregadas (como estaba en el código)
query = """
SELECT COUNT(*) as total, SUM(total) as valor
FROM requisicion
WHERE estado = 'Entregada' AND activo = 1
"""
entregadas = ejecutar_query(query)[0]
print(f"\n   PUNTO 7: Requisiciones ENTREGADAS")
print(f"   Búsqueda: estado='Entregada'")
print(f"   Encontrado: {entregadas['total']} (Valor: ${entregadas['valor'] or 0:,.2f})")

# Estado Recibida (estado real final)
query = """
SELECT COUNT(*) as total, SUM(total) as valor
FROM requisicion
WHERE estado = 'Recibida' AND activo = 1
"""
recibidas = ejecutar_query(query)[0]
print(f"\n   ESTADO REAL: Requisiciones RECIBIDAS")
print(f"   Búsqueda: estado='Recibida'")
print(f"   Encontrado: {recibidas['total']} (Valor: ${recibidas['valor'] or 0:,.2f})")

# Punto 8 - Pendientes (como estaba en el código)
query = """
SELECT COUNT(*) as total, SUM(total) as valor
FROM requisicion
WHERE (estado = 'Pendiente' OR estado = 'Aprobada') AND activo = 1
"""
pendientes = ejecutar_query(query)[0]
print(f"\n   PUNTO 8: Requisiciones PENDIENTES")
print(f"   Búsqueda: estado IN ('Pendiente', 'Aprobada')")
print(f"   Encontrado: {pendientes['total']} (Valor: ${pendientes['valor'] or 0:,.2f})")

# Estados NO finalizados
query = """
SELECT COUNT(*) as total, SUM(total) as valor
FROM requisicion
WHERE estado NOT IN ('Recibida', 'Rechazada') AND activo = 1
"""
no_finalizadas = ejecutar_query(query)[0]
print(f"\n   ESTADOS NO FINALIZADOS: (Pendiente, Validada, Aprobada, Entregada)")
print(
    f"   Encontrado: {no_finalizadas['total']} (Valor: ${no_finalizadas['valor'] or 0:,.2f})"
)

print("\n" + "=" * 80)
print("CONCLUSIONES")
print("=" * 80)

if entregadas["total"] == 0 and recibidas["total"] > 0:
    print(f"\n⚠️  PROBLEMA EN PUNTO 7:")
    print(f"    El código busca estado='Entregada' pero encontró 0 registros")
    print(f"    El estado final real es 'Recibida' con {recibidas['total']} registros")
    print(f"    ✗ SOLUCIÓN: Cambiar filtro de 'Entregada' a 'Recibida'")

if entregadas["total"] > 0 and entregadas["total"] < recibidas["total"]:
    print(f"\n⚠️  ESTADO INTERMEDIO DETECTADO:")
    print(f"    Hay {entregadas['total']} requisiciones en estado 'Entregada'")
    print(f"    Hay {recibidas['total']} requisiciones en estado 'Recibida'")

print("\n✓ Análisis completado exitosamente")
