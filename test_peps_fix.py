import sqlite3
import json
from datetime import datetime

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 100)
print("TEST: VERIFICACIÓN DE DATOS PEPS/FIFO DESPUÉS DEL FIX")
print("=" * 100)

# Producto PROD-001
cursor.execute("SELECT id, sku, nombre FROM productos WHERE sku = 'PROD-001'")
prod = cursor.fetchone()

if prod:
    prod_id, sku, nombre = prod

    print(f"\n✅ PRODUCTO: {nombre} ({sku})")
    print("-" * 100)

    # Stock
    cursor.execute(
        "SELECT stock_actual, costo_promedio, costo_unitario FROM productos WHERE id = ?",
        (prod_id,),
    )
    stock, costo_prom, costo_unit = cursor.fetchone()
    print(f"  Stock Actual: {stock}")
    print(f"  Costo Promedio: {costo_prom}")
    print(f"  Costo Unitario: {costo_unit}")

    # Lotes
    print(f"\n  LOTES (ordenados por fecha):")
    cursor.execute(
        """
    SELECT id, codigo_lote, cantidad_disponible, costo_unitario, fecha_entrada, fecha_vencimiento
    FROM lotes
    WHERE producto_id = ?
    ORDER BY fecha_entrada ASC
    """,
        (prod_id,),
    )

    lotes = cursor.fetchall()
    if lotes:
        for lote in lotes:
            lote_id, codigo, cantidad, costo, fecha_entrada, fecha_venc = lote
            print(f"    • ID: {lote_id}, Código: {codigo}")
            print(f"      Cantidad: {cantidad}, Costo: {costo}")
            print(f"      Fecha Entrada: {fecha_entrada}")
            if fecha_venc:
                print(f"      Fecha Vencimiento: {fecha_venc}")
    else:
        print("    ⚠️  No hay lotes")

# Estadísticas generales
print("\n\n📊 ESTADÍSTICAS DEL MÓDULO PEPS/FIFO")
print("=" * 100)

cursor.execute("SELECT COUNT(*) FROM productos WHERE CAST(stock_actual AS FLOAT) > 0")
productos_con_stock = cursor.fetchone()[0]

cursor.execute(
    "SELECT COUNT(*) FROM lotes WHERE CAST(cantidad_disponible AS FLOAT) > 0"
)
lotes_activos = cursor.fetchone()[0]

cursor.execute(
    "SELECT SUM(CAST(cantidad_disponible AS FLOAT) * CAST(costo_unitario AS FLOAT)) FROM lotes"
)
valor_lotes = cursor.fetchone()[0] or 0

print(f"  Productos con stock: {productos_con_stock}")
print(f"  Lotes activos: {lotes_activos}")
print(f"  Valor total en lotes: ${valor_lotes:,.2f}")

print("\n\n✅ VERIFICACIÓN COMPLETADA")
print("=" * 100)
print(
    """
ANTES (Problema):
  • API retornaba solo datos agregados
  • JavaScript hardcodeaba "Lote Principal"
  • Fecha mostraba "N/A"
  • Sin información real de lotes

DESPUÉS (Solución):
  • API retorna datos completos de lotes desde BD
  • JavaScript consume datos del endpoint /analisis-peps-fifo
  • Fechas reales desde table lotes.fecha_entrada
  • Códigos de lote reales desde lotes.codigo_lote
  
PRÓXIMO PASO:
  • Probar en el navegador que aparezcan fechas y lotes correctos
  • Verificar que aparezcan fechas como 2025-01-01
  • Verificar que los lotes muestren "INICIAL-1", "INICIAL-2", etc.
"""
)

conn.close()
