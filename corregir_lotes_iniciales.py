#!/usr/bin/env python3
"""Corregir lotes FIFO creados incorrectamente"""

from app import app, db
from src.models.inventario import Producto
from src.models.trazabilidad_fifo import TrazabilidadLotesFifo
from src.models.compras import OrdenCompra

print("\nELIMINANDO LOTES OC-INICIAL CREADOS INCORRECTAMENTE...")
print("=" * 80)

with app.app_context():
    # Buscar todos los lotes OC-INICIAL
    oc_inicial = OrdenCompra.query.filter_by(numero="OC-INICIAL").first()

    if not oc_inicial:
        print("No se encontró OC-INICIAL")
        exit(1)

    lotes_inicial = TrazabilidadLotesFifo.query.filter_by(
        orden_compra_id=oc_inicial.id
    ).all()

    print(f"Encontrados {len(lotes_inicial)} lotes OC-INICIAL para eliminar")

    for lote in lotes_inicial:
        print(
            f"  Eliminando: {lote.numero_lote} (Producto ID {lote.producto_id}, {lote.cantidad_inicial:.0f} unidades)"
        )
        db.session.delete(lote)

    db.session.commit()
    print(f"\n[OK] {len(lotes_inicial)} lotes eliminados")

    # Ahora recrear CORRECTAMENTE
    print("\nCREANDO LOTES FIFO CORRECTAMENTE...")
    print("=" * 80)

    productos = Producto.query.filter(Producto.activo == True).all()

    lotes_creados = 0
    lotes_error = 0

    for i, producto in enumerate(productos, 1):
        try:
            # Calcular stock disponible actual en FIFO
            lotes = TrazabilidadLotesFifo.query.filter_by(producto_id=producto.id).all()
            stock_fifo = sum(l.cantidad_disponible for l in lotes)
            stock_actual = producto.stock_actual or 0

            diferencia = stock_actual - stock_fifo

            # Si hay diferencia POSITIVA, crear lote
            if diferencia > 0.01:
                numero_lote = f"OC-INICIAL-{producto.id}"

                nuevo_lote = TrazabilidadLotesFifo(
                    producto_id=producto.id,
                    orden_compra_id=oc_inicial.id,
                    numero_lote=numero_lote,
                    cantidad_inicial=diferencia,
                    cantidad_distribuida=0,
                    cantidad_disponible=diferencia,
                    fecha_entrada=(
                        producto.creado_en.date()
                        if hasattr(producto.creado_en, "date")
                        else producto.creado_en
                    ),
                    proveedor_id=3,
                    estado="Disponible",
                )

                db.session.add(nuevo_lote)
                db.session.flush()

                lotes_creados += 1
                print(
                    f"  [{i}] OK: {producto.sku} | {diferencia:.0f} unidades | {numero_lote}"
                )

            # Si diferencia es NEGATIVA o CERO, no hacer nada (ya está balanceado o tiene exceso)
            elif abs(diferencia) > 0.01:
                print(
                    f"  [{i}] SKIP: {producto.sku} | Diferencia negativa ({diferencia:.0f}) - revisar manualmente"
                )

        except Exception as e:
            lotes_error += 1
            print(f"  [{i}] ERROR {producto.sku}: {str(e)[:60]}")

    db.session.commit()

    print(f"\n[RESULTADO]")
    print(f"  Lotes creados correctamente: {lotes_creados}")
    print(f"  Errores: {lotes_error}")
    print(f"  Total procesados: {len(productos)}")
