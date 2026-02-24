import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
c = conn.cursor()

print("=== DETALLE DE MOVIMIENTOS DE REQ-011225-0 ===")

requisicion_numero = "REQ-011225-074"

# Obtener ID de la requisición
c.execute("SELECT id FROM requisiciones WHERE numero = ?", (requisicion_numero,))
req_result = c.fetchone()
if not req_result:
    print(f"Requisición {requisicion_numero} no encontrada")
    conn.close()
    exit()

req_id = req_result[0]

# Obtener productos de la requisición
c.execute(
    """
    SELECT dr.producto_id, p.nombre, dr.cantidad_entregada
    FROM requisiciones_detalle dr
    JOIN productos p ON dr.producto_id = p.id
    WHERE dr.requisicion_id = ?
""",
    (req_id,),
)

productos = c.fetchall()

for producto_id, nombre, cant_entregada in productos:
    print(f"\nProducto: {nombre} (ID: {producto_id})")
    print(f"Cantidad entregada: {cant_entregada}")
    print("-" * 50)

    # Obtener TODOS los movimientos de salida
    c.execute(
        """
        SELECT mi.id, mi.fecha, mi.cantidad, mi.notas, mi.created_at
        FROM movimientos_inventario mi
        WHERE mi.producto_id = ?
        AND mi.referencia_tipo = 'requisicion'
        AND mi.referencia_id = ?
        AND mi.tipo = 'SALIDA'
        ORDER BY mi.created_at, mi.id
    """,
        (producto_id, req_id),
    )

    movimientos = c.fetchall()
    total_movido = sum(mov[2] for mov in movimientos)

    print(f"Movimientos encontrados: {len(movimientos)}")
    print(f"Total movido: {total_movido}")
    print(f"Diferencia: {total_movido - cant_entregada}")
    print()

    for mov_id, fecha, cantidad, notas, created_at in movimientos:
        print(f"  Mov ID {mov_id}:")
        print(f"    Fecha: {fecha}")
        print(f"    Cantidad: {cantidad}")
        print(f"    Notas: {notas or 'N/A'}")
        print(f"    Creado: {created_at}")
        print()

print("\n" + "=" * 60)

# Verificar si hay algún patrón en las fechas de creación
print("ANÁLISIS DE PATRÓN EN FECHAS DE CREACIÓN:")

c.execute(
    """
    SELECT mi.producto_id, p.nombre, mi.created_at, mi.cantidad
    FROM movimientos_inventario mi
    JOIN productos p ON mi.producto_id = p.id
    WHERE mi.referencia_tipo = 'requisicion'
    AND mi.referencia_id = ?
    AND mi.tipo = 'SALIDA'
    ORDER BY mi.created_at
""",
    (req_id,),
)

todos_movimientos = c.fetchall()

fechas_creacion = {}
for prod_id, nombre, created_at, cantidad in todos_movimientos:
    if created_at not in fechas_creacion:
        fechas_creacion[created_at] = []
    fechas_creacion[created_at].append((prod_id, nombre, cantidad))

print(f"Fechas de creación distintas: {len(fechas_creacion)}")
for fecha, movimientos_fecha in fechas_creacion.items():
    print(f"\nFecha: {fecha}")
    print(f"Movimientos en esta fecha: {len(movimientos_fecha)}")
    for prod_id, nombre, cantidad in movimientos_fecha:
        print(f"  {nombre}: {cantidad}")

conn.close()
