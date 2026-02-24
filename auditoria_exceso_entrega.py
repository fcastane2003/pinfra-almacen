import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 90)
print("AUDITORIA: REQUISICIONES CON EXCESO DE ENTREGA (entregado > solicitado)")
print("=" * 90)

# Buscar TODOS los productos con este problema
cursor.execute(
    """
    SELECT p.sku, p.nombre, r.numero, r.fecha_entrega, r.estado,
           rd.cantidad_solicitada, rd.cantidad_entregada,
           rd.cantidad_entregada - rd.cantidad_solicitada as exceso
    FROM requisiciones_detalle rd
    JOIN requisiciones r ON rd.requisicion_id = r.id
    JOIN productos p ON rd.producto_id = p.id
    WHERE rd.cantidad_entregada > rd.cantidad_solicitada
    AND r.estado = 'Entregada'
    ORDER BY p.sku, r.fecha_entrega DESC
"""
)

rows = cursor.fetchall()
print(f"\nTotal registros con exceso: {len(rows)}\n")

if rows:
    print(
        f"{'SKU':<12} {'Producto':<28} {'Requisicion':<18} {'Sol':<6} {'Ent':<6} {'Exc':<6}"
    )
    print("-" * 85)

    productos_afectados = {}
    for row in rows:
        sku, prod, req, fecha, estado, sol, ent, exc = row
        print(
            f"{sku:<12} {prod[:26]:<28} {req:<18} {int(sol):<6} {int(ent):<6} {int(exc):<6}"
        )
        if sku not in productos_afectados:
            productos_afectados[sku] = {
                "nombre": prod,
                "total_exceso": 0,
                "registros": 0,
            }
        productos_afectados[sku]["total_exceso"] += exc
        productos_afectados[sku]["registros"] += 1

    print("\n" + "=" * 90)
    print("RESUMEN POR PRODUCTO:")
    print("=" * 90)
    print(f"{'SKU':<12} {'Producto':<35} {'Registros':<10} {'Exceso Total':<12}")
    print("-" * 70)
    total_exceso_global = 0
    for sku, data in sorted(productos_afectados.items()):
        print(
            f"{sku:<12} {data['nombre'][:33]:<35} {data['registros']:<10} {int(data['total_exceso']):<12}"
        )
        total_exceso_global += data["total_exceso"]

    print(f"\nTotal productos afectados: {len(productos_afectados)}")
    print(f"Total exceso global: {int(total_exceso_global)} unidades")
else:
    print("No se encontraron registros con exceso de entrega.")

conn.close()
