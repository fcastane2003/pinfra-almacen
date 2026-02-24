import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
c = conn.cursor()

print("=== VALIDACIÓN PROFUNDA DE TODOS LOS PRODUCTOS ===")
print("Verificando balances y consistencia de inventario...")
print()

# Obtener todos los productos con su stock actual
c.execute(
    """
    SELECT p.id, p.sku, p.nombre, p.stock_actual
    FROM productos p
    ORDER BY p.sku
"""
)
productos = c.fetchall()

productos_correctos = []
productos_incorrectos = []
productos_sin_movimientos = []

for prod_id, sku, nombre, stock_actual in productos:
    # Asumir stock inicial = 0 (ya que no está registrado en la tabla)
    stock_inicial = 0
    # Calcular entradas totales
    c.execute(
        """
        SELECT COALESCE(SUM(cantidad), 0)
        FROM movimientos_inventario
        WHERE producto_id = ? AND tipo = 'ENTRADA'
    """,
        (prod_id,),
    )
    entradas_total = c.fetchone()[0]

    # Calcular salidas totales
    c.execute(
        """
        SELECT COALESCE(SUM(cantidad), 0)
        FROM movimientos_inventario
        WHERE producto_id = ? AND tipo = 'SALIDA'
    """,
        (prod_id,),
    )
    salidas_total = c.fetchone()[0]

    # Calcular balance esperado
    balance_esperado = stock_inicial + entradas_total - salidas_total

    # Verificar si coincide
    diferencia = stock_actual - balance_esperado

    if entradas_total == 0 and salidas_total == 0:
        productos_sin_movimientos.append((sku, nombre, stock_actual, stock_inicial))
    elif abs(diferencia) < 0.01:  # Considerar correcto si diferencia es menor a 0.01
        productos_correctos.append(
            (
                sku,
                nombre,
                stock_actual,
                entradas_total,
                salidas_total,
                balance_esperado,
            )
        )
    else:
        productos_incorrectos.append(
            (
                sku,
                nombre,
                stock_actual,
                entradas_total,
                salidas_total,
                balance_esperado,
                diferencia,
            )
        )

print("=== RESULTADOS DE LA VALIDACIÓN ===")
print()

total_productos = len(productos)
print(f"📊 Total productos analizados: {total_productos}")
print(
    f"✅ Productos correctos: {len(productos_correctos)} ({len(productos_correctos)/total_productos*100:.1f}%)"
)
print(
    f"❌ Productos incorrectos: {len(productos_incorrectos)} ({len(productos_incorrectos)/total_productos*100:.1f}%)"
)
print(
    f"📦 Productos sin movimientos: {len(productos_sin_movimientos)} ({len(productos_sin_movimientos)/total_productos*100:.1f}%)"
)
print()

# Mostrar productos incorrectos (los más importantes)
if productos_incorrectos:
    print("=== ❌ PRODUCTOS CON INCONSISTENCIAS ===")
    print("Producto | Stock Actual | Entradas | Salidas | Esperado | Diferencia")
    print("-" * 75)

    for sku, nombre, stock_act, ent, sal, esp, dif in productos_incorrectos:
        print(f"{sku} | {stock_act:>12} | {ent:>8} | {sal:>7} | {esp:>8} | {dif:>+10}")
    print()

# Análisis detallado de productos incorrectos
print("=== 🔍 ANÁLISIS DETALLADO DE INCONSISTENCIAS ===")

for sku, nombre, stock_act, ent, sal, esp, dif in productos_incorrectos:
    print(f"\n🔸 {sku} - {nombre}")
    print(f"   Stock actual: {stock_act}")
    print(f"   Cálculo esperado: 0 + {ent} - {sal} = {esp}")
    print(f"   Diferencia: {dif}")

    # Mostrar movimientos detallados para entender el problema
    c.execute(
        """
        SELECT tipo, referencia_tipo, cantidad, fecha
        FROM movimientos_inventario
        WHERE producto_id = ?
        ORDER BY fecha
    """,
        (prod_id,),
    )

    movimientos = c.fetchall()
    if movimientos:
        print("   Últimos 5 movimientos:")
        for tipo, ref_tipo, cant, fecha in movimientos[-5:]:
            print(f"     {tipo} | {ref_tipo or 'N/A'} | {cant} | {fecha}")
    else:
        print("   No hay movimientos registrados")

print()
print("=== ✅ MUESTRA DE PRODUCTOS CORRECTOS ===")

# Mostrar una muestra de productos correctos
muestra_correctos = (
    productos_correctos[:5] if len(productos_correctos) > 5 else productos_correctos
)
for sku, nombre, stock_act, ent, sal, esp in muestra_correctos:
    print(f"✅ {sku} ({nombre[:25]}...): Stock={stock_act}, Esperado={esp}, OK")

if len(productos_correctos) > 5:
    print(f"   ... y {len(productos_correctos) - 5} productos correctos más")

print()
print("=== 📦 PRODUCTOS SIN MOVIMIENTOS ===")

for sku, nombre, stock_act, stock_ini in productos_sin_movimientos[:10]:
    print(f"📦 {sku} ({nombre[:30]}...): Stock={stock_act}, Inicial={stock_ini}")

if len(productos_sin_movimientos) > 10:
    print(f"   ... y {len(productos_sin_movimientos) - 10} productos más")

print()
print("=== 🎯 CONCLUSIONES ===")

if len(productos_incorrectos) == 0:
    print("🎉 ¡EXCELENTE! Todos los productos tienen balances correctos.")
elif len(productos_incorrectos) / total_productos < 0.1:  # Menos del 10%
    print(
        f"👍 La mayoría de productos están correctos ({len(productos_correctos)} de {total_productos})."
    )
    print(f"   Solo {len(productos_incorrectos)} productos necesitan revisión.")
else:
    print(
        f"⚠️ Se encontraron {len(productos_incorrectos)} productos con inconsistencias."
    )
    print("   Se requiere revisión detallada del sistema de inventario.")

conn.close()
