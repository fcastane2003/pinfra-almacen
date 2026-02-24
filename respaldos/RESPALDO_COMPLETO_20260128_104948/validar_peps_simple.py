import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 100)
print("VERIFICACIÓN: MÓDULO PEPS/FIFO - DATOS DE LOTES Y FECHAS")
print("=" * 100)

# 1. Tabla de lotes
print("\n1️⃣  TABLA 'LOTES' - ESTRUCTURA Y DATOS")
print("-" * 100)
cursor.execute("SELECT COUNT(*) FROM lotes")
total_lotes = cursor.fetchone()[0]
print(f"Total de lotes registrados: {total_lotes}")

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
            f"  • ID: {lote[0]:<3} | Código: {lote[1]:<20} | Prod: {lote[2]:<5} | Cant: {lote[3]:<10} | Costo: {lote[4]:<8} | Entrada: {lote[5]} | Venc: {lote[6]}"
        )
else:
    print("⚠️  LA TABLA LOTES ESTÁ VACÍA")

# 2. Movimientos de inventario
print("\n\n2️⃣  TABLA 'MOVIMIENTOS_INVENTARIO' - ÚLTIMAS ENTRADAS")
print("-" * 100)
cursor.execute(
    """
SELECT COUNT(*) FROM movimientos_inventario WHERE tipo = 'ENTRADA'
"""
)
total_entradas = cursor.fetchone()[0]
print(f"Total movimientos de ENTRADA: {total_entradas}")

if total_entradas > 0:
    cursor.execute(
        """
    SELECT id, tipo, producto_id, cantidad, fecha, lote_id
    FROM movimientos_inventario
    WHERE tipo = 'ENTRADA'
    ORDER BY fecha DESC
    LIMIT 10
    """
    )
    movimientos = cursor.fetchall()
    print("\nÚltimas 10 entradas:")
    for mov in movimientos:
        print(
            f"  • ID: {mov[0]:<5} | Tipo: {mov[1]:<8} | Prod: {mov[2]:<5} | Cant: {mov[3]:<10} | Fecha: {mov[4]} | Lote ID: {mov[5]}"
        )

# 3. Productos y movimientos asociados
print("\n\n3️⃣  ANÁLISIS: PRODUCTO PROD-001")
print("-" * 100)
cursor.execute(
    "SELECT id, sku, nombre, stock_actual FROM productos WHERE sku = 'PROD-001'"
)
prod = cursor.fetchone()
if prod:
    print(f"Producto encontrado:")
    print(f"  ID: {prod[0]}")
    print(f"  SKU: {prod[1]}")
    print(f"  Nombre: {prod[2]}")
    print(f"  Stock Actual: {prod[3]}")

    prod_id = prod[0]

    # Lotes del producto
    cursor.execute(
        """
    SELECT id, codigo_lote, cantidad_disponible, fecha_entrada
    FROM lotes
    WHERE producto_id = ?
    """,
        (prod_id,),
    )
    lotes_prod = cursor.fetchall()
    print(f"\n  Lotes registrados: {len(lotes_prod)}")
    if lotes_prod:
        for lote in lotes_prod:
            print(
                f"    - ID: {lote[0]}, Código: {lote[1]}, Cantidad: {lote[2]}, Fecha: {lote[3]}"
            )
    else:
        print(f"    ⚠️  SIN LOTES")

    # Movimientos del producto
    cursor.execute(
        """
    SELECT tipo, cantidad, fecha
    FROM movimientos_inventario
    WHERE producto_id = ?
    ORDER BY fecha DESC
    LIMIT 5
    """,
        (prod_id,),
    )
    movs = cursor.fetchall()
    print(f"\n  Movimientos recientes: {len(movs)}")
    if movs:
        for mov in movs:
            print(f"    - {mov[0]}: {mov[1]} unidades el {mov[2]}")
else:
    print("Producto PROD-001 no encontrado")

print("\n\n" + "=" * 100)
print("📋 RESUMEN DE PROBLEMAS")
print("=" * 100)

if total_lotes == 0:
    print(
        """
    ❌ PROBLEMA 1: TABLA LOTES VACÍA
       - La tabla 'lotes' existe pero no tiene registros
       - El módulo PEPS/FIFO no puede obtener datos reales de lotes
       - Por eso muestra "Lote Principal" como hardcoded en JavaScript

    ❌ PROBLEMA 2: FECHAS NO DISPONIBLES
       - Sin lotes, no hay datos de fecha_entrada
       - El JavaScript intenta acceder a p.fecha_ultima_entrada que NO EXISTE
       - Por eso muestra "N/A"

    ✅ SOLUCIÓN:
       1. Crear lotes automáticamente al procesar movimientos de inventario
       2. Actualizar el endpoint /analisis-peps-fifo para retornar datos de lotes
       3. Corregir el JavaScript para consumir datos del API en lugar de hardcodear
    """
    )
else:
    print(
        f"""
    ✅ Hay {total_lotes} lotes registrados - datos disponibles
    
    Próximo paso: Actualizar API para retornar datos de lotes
    """
    )

conn.close()
