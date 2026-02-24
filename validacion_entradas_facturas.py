import sqlite3
from collections import defaultdict

conn = sqlite3.connect("instance/almacen_pinfra.db")
c = conn.cursor()

print("=== VALIDACIÓN DE ENTRADAS POR FACTURAS ===")
print(
    "Verificando que los productos en facturas se agregaron correctamente al inventario"
)
print()

# Obtener todas las facturas completadas con sus detalles
c.execute(
    """
    SELECT f.id, f.numero_factura, f.fecha_factura,
           df.producto_id, p.nombre, df.cantidad
    FROM facturas f
    JOIN facturas_detalle df ON f.id = df.factura_id
    JOIN productos p ON df.producto_id = p.id
    WHERE f.estado = 'Completada'
    ORDER BY f.fecha_factura, f.numero_factura
"""
)

facturas_detalle = c.fetchall()

print(f"Facturas completadas analizadas: {len(set(f[0] for f in facturas_detalle))}")
print(f"Total líneas de productos en facturas: {len(facturas_detalle)}")
print()

# Verificar movimientos de inventario para cada línea de factura
validaciones_entradas = []
problemas_entradas = []

for (
    factura_id,
    numero_factura,
    fecha_factura,
    producto_id,
    nombre,
    cantidad_factura,
) in facturas_detalle:
    # Buscar movimientos de entrada por esta factura y producto
    c.execute(
        """
        SELECT SUM(mi.cantidad), COUNT(*)
        FROM movimientos_inventario mi
        WHERE mi.producto_id = ?
        AND mi.referencia_tipo = 'factura'
        AND mi.referencia_id = ?
        AND mi.tipo = 'ENTRADA'
    """,
        (producto_id, factura_id),
    )

    resultado = c.fetchone()
    cantidad_movimiento = resultado[0] if resultado[0] else 0
    num_movimientos = resultado[1] if resultado[1] else 0

    diferencia = cantidad_factura - cantidad_movimiento

    if abs(diferencia) < 0.01:
        validaciones_entradas.append(
            {
                "factura": numero_factura,
                "producto": nombre,
                "cantidad_factura": cantidad_factura,
                "cantidad_movimiento": cantidad_movimiento,
                "estado": "CORRECTO",
            }
        )
    else:
        problemas_entradas.append(
            {
                "factura": numero_factura,
                "producto": nombre,
                "cantidad_factura": cantidad_factura,
                "cantidad_movimiento": cantidad_movimiento,
                "diferencia": diferencia,
                "num_movimientos": num_movimientos,
            }
        )

print("RESULTADOS DE VALIDACIÓN DE ENTRADAS:")
print("=" * 80)
print(f"[OK] Entradas correctas: {len(validaciones_entradas)}")
print(f"[ERROR] Problemas encontrados: {len(problemas_entradas)}")
print()

if problemas_entradas:
    print("DETALLE DE PROBLEMAS EN ENTRADAS:")
    print("-" * 80)
    print("Factura     | Producto               | Cant Fact | Cant Mov | Dif | Movs")
    print("-" * 80)
    for prob in problemas_entradas[:10]:  # Mostrar primeros 10
        print(
            f"{prob['factura'][:12]:<12} | {prob['producto'][:20]:<20} | {prob['cantidad_factura']:>9} | {prob['cantidad_movimiento']:>8} | {prob['diferencia']:>+4} | {prob['num_movimientos']:>4}"
        )

    if len(problemas_entradas) > 10:
        print(f"... y {len(problemas_entradas) - 10} problemas más")

else:
    print("[OK] TODAS las entradas por facturas son correctas")

print("\n" + "=" * 80)

# Resumen por factura
facturas_resumen = defaultdict(
    lambda: {"productos": 0, "total_factura": 0, "total_movimientos": 0, "problemas": 0}
)

for item in validaciones_entradas + problemas_entradas:
    facturas_resumen[item["factura"]]["productos"] += 1
    facturas_resumen[item["factura"]]["total_factura"] += item["cantidad_factura"]
    facturas_resumen[item["factura"]]["total_movimientos"] += item[
        "cantidad_movimiento"
    ]
    if "diferencia" in item and abs(item["diferencia"]) > 0.01:
        facturas_resumen[item["factura"]]["problemas"] += 1

print("RESUMEN POR FACTURA:")
print("-" * 80)
print("Factura     | Productos | Total Fact | Total Mov | Problemas")
print("-" * 80)
for factura, datos in sorted(facturas_resumen.items()):
    problemas = "[ERROR]" if datos["problemas"] > 0 else "[OK]"
    print(
        f"{factura[:12]:<12} | {datos['productos']:>9} | {datos['total_factura']:>10} | {datos['total_movimientos']:>9} | {problemas}"
    )

conn.close()
