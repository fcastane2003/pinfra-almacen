import sqlite3
from datetime import datetime

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 100)
print("VERIFICACIÓN: MÓDULO PEPS/FIFO - DATOS DE LOTES Y FECHAS")
print("=" * 100)

# 1. Productos con stock
print("\n1️⃣  PRODUCTOS CON STOCK")
print("-" * 100)
cursor.execute(
    """
SELECT 
    p.id, p.sku, p.nombre, p.stock_actual, p.costo_promedio, p.costo_unitario
FROM productos p
WHERE CAST(p.stock_actual AS FLOAT) > 0
LIMIT 5
"""
)
productos = cursor.fetchall()
print(
    f"Total con stock: {len(cursor.execute('SELECT COUNT(*) FROM productos WHERE CAST(stock_actual AS FLOAT) > 0').fetchone())}"
)
print("\nPrimeros 5 productos:")
for prod in productos:
    print(
        f"  • ID: {prod[0]}, SKU: {prod[1]}, Nombre: {prod[2]}, Stock: {prod[3]}, Costo: {prod[4]}"
    )

# 2. Lotes disponibles
print("\n2️⃣  TABLA LOTES - DATOS REALES")
print("-" * 100)
cursor.execute("SELECT COUNT(*) FROM lotes")
total_lotes = cursor.fetchone()[0]
print(f"Total de lotes en BD: {total_lotes}")

if total_lotes > 0:
    cursor.execute(
        """
    SELECT id, codigo_lote, producto_id, cantidad_disponible, costo_unitario, fecha_entrada, fecha_vencimiento
    FROM lotes
    LIMIT 10
    """
    )
    lotes = cursor.fetchall()
    print("\nPrimeros 10 lotes:")
    for lote in lotes:
        print(
            f"  • ID: {lote[0]}, Código: {lote[1]}, Prod ID: {lote[2]}, Cantidad: {lote[3]}, Costo: {lote[4]}, Entrada: {lote[5]}, Vencimiento: {lote[6]}"
        )
else:
    print("⚠️  NO HAY LOTES REGISTRADOS EN LA BD")

# 3. Movimientos de inventario
print("\n3️⃣  MOVIMIENTOS DE INVENTARIO - ÚLTIMAS ENTRADAS")
print("-" * 100)
cursor.execute(
    """
SELECT 
    m.id, m.tipo, m.producto_id, m.cantidad, m.costo_unitario, 
    m.referencia_tipo, m.referencia_id, m.fecha, m.lote_id
FROM movimientos_inventario m
WHERE m.tipo = 'ENTRADA'
ORDER BY m.fecha DESC
LIMIT 10
"""
)
movimientos = cursor.fetchall()
print(
    f"Total movimientos de ENTRADA: {cursor.execute('SELECT COUNT(*) FROM movimientos_inventario WHERE tipo = ?', ('ENTRADA',)).fetchone()[0]}"
)
print("\nÚltimas 10 entradas:")
for mov in movimientos:
    print(
        f"  • ID: {mov[0]}, Tipo: {mov[1]}, Prod ID: {mov[2]}, Cant: {mov[3]}, Costo: {mov[4]}, Ref: {mov[5]}-{mov[6]}, Fecha: {mov[7]}, Lote ID: {mov[8]}"
    )

# 4. Análisis por producto
print("\n4️⃣  ANÁLISIS DETALLADO: PRODUCTO PROD-001")
print("-" * 100)
cursor.execute("SELECT id FROM productos WHERE sku = 'PROD-001'")
result = cursor.fetchone()
if result:
    prod_id = result[0]
    print(f"Producto ID: {prod_id}")

    # Datos del producto
    cursor.execute(
        "SELECT sku, nombre, stock_actual FROM productos WHERE id = ?", (prod_id,)
    )
    p = cursor.fetchone()
    print(f"  SKU: {p[0]}")
    print(f"  Nombre: {p[1]}")
    print(f"  Stock Actual: {p[2]}")

    # Lotes asociados
    print(f"\n  LOTES DEL PRODUCTO:")
    cursor.execute(
        """
    SELECT id, codigo_lote, cantidad_disponible, costo_unitario, fecha_entrada, fecha_vencimiento
    FROM lotes
    WHERE producto_id = ?
    ORDER BY fecha_entrada ASC
    """,
        (prod_id,),
    )
    lotes_prod = cursor.fetchall()
    if lotes_prod:
        for lote in lotes_prod:
            print(
                f"    - Código: {lote[1]}, Cantidad: {lote[2]}, Costo: {lote[3]}, Entrada: {lote[4]}, Venc: {lote[5]}"
            )
    else:
        print(f"    ⚠️  NO HAY LOTES REGISTRADOS")

    # Movimientos
    print(f"\n  MOVIMIENTOS:")
    cursor.execute(
        """
    SELECT tipo, cantidad, fecha, lote_id
    FROM movimientos_inventario
    WHERE producto_id = ?
    ORDER BY fecha DESC
    LIMIT 5
    """,
        (prod_id,),
    )
    movs = cursor.fetchall()
    if movs:
        for mov in movs:
            print(f"    - {mov[0]}: {mov[1]} unidades el {mov[2]} (Lote ID: {mov[3]})")
    else:
        print(f"    ⚠️  NO HAY MOVIMIENTOS")

print("\n" + "=" * 100)
print("CONCLUSIÓN:")
print("=" * 100)
print(
    """
❌ PROBLEMA IDENTIFICADO:
   1. La tabla 'lotes' existe pero está VACÍA (0 registros)
   2. El JavaScript muestra "Lote Principal" como hardcoded
   3. La fecha muestra "N/A" porque no hay datos de entrada reales

✅ SOLUCIONES RECOMENDADAS:
   1. Crear lotes automáticamente en los movimientos de entrada
   2. Actualizar el API endpoint para retornar datos reales de lotes
   3. Corregir el JavaScript para consumir los datos del API en lugar de hardcodear

📋 PASOS A IMPLEMENTAR:
   1. Modificar el endpoint /analisis-peps-fifo para retornar datos de lotes reales
   2. Crear lotes cuando se registran entradas en inventario
   3. Actualizar static/js/reportes.js para usar datos reales
"""
)

conn.close()
