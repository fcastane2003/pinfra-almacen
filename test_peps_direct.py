#!/usr/bin/env python
from app import app, db
from src.models.inventario import Lote, Producto

app.app_context().push()

# Obtener productos que tengan lotes con cantidad disponible > 0
productos_ids_con_lotes = (
    db.session.query(Lote.producto_id)
    .filter(Lote.cantidad_disponible > 0)
    .distinct()
    .all()
)
producto_ids = [p[0] for p in productos_ids_con_lotes]

print(f"Productos con lotes: {len(producto_ids)}")

if not producto_ids:
    productos = Producto.query.filter(Producto.stock_actual > 0).all()
else:
    productos = Producto.query.filter(Producto.id.in_(producto_ids)).all()

print(f"Productos encontrados: {len(productos)}")

analisis = []
for i, p in enumerate(productos[:3]):
    print(f"\nProducto {i+1}: {p.nombre} ({p.sku})")

    # Obtener lotes del producto ordenados por fecha de entrada (FIFO)
    lotes = (
        Lote.query.filter_by(producto_id=p.id).order_by(Lote.fecha_entrada.asc()).all()
    )

    print(f"  Lotes totales: {len(lotes)}")

    # Construir lista de lotes con datos reales
    lotes_data = []
    fecha_entrada_mas_antigua = None

    for lote in lotes:
        if lote.cantidad_disponible > 0:
            # Usar costo del lote o del producto, fallback a 0
            costo_lote = (
                float(lote.costo_unitario)
                if lote.costo_unitario
                else float(p.costo_promedio or p.costo_unitario or 0)
            )

            lotes_data.append(
                {
                    "lote_id": lote.id,
                    "codigo_lote": lote.codigo_lote,
                    "cantidad": float(lote.cantidad_disponible),
                    "costo_unitario": costo_lote,
                    "fecha_entrada": (
                        str(lote.fecha_entrada) if lote.fecha_entrada else None
                    ),
                    "fecha_vencimiento": (
                        str(lote.fecha_vencimiento) if lote.fecha_vencimiento else None
                    ),
                    "valor_lote": float(lote.cantidad_disponible) * costo_lote,
                }
            )
            if fecha_entrada_mas_antigua is None:
                fecha_entrada_mas_antigua = lote.fecha_entrada

    print(f"  Lotes con cantidad > 0: {len(lotes_data)}")
    if lotes_data:
        for j, l in enumerate(lotes_data[:2]):
            print(
                f"    {j+1}. {l['codigo_lote']} | {l['cantidad']} units @ ${l['costo_unitario']} = ${l['valor_lote']}"
            )

print(f"\n[OK] Análisis PEPS/FIFO generado correctamente")
