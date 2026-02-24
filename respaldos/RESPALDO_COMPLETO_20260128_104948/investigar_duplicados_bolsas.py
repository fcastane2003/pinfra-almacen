#!/usr/bin/env python
# -*- coding: utf-8 -*-

from app import app, db
from src.models import (
    Producto,
    OrdenCompraDetalle,
    OrdenCompra,
)
from sqlalchemy import func

# Configuración de las 11 órdenes de compra reales
ordenes_compra_reales = [
    "OC-927",
    "OC-926",
    "OC-909",
    "OC-910",
    "OC-908",
    "OC-891",
    "OC-890",
    "OC-894",
    "OC-892",
    "OC-865",
    "OC-859",
]

print(f"\n{'='*100}")
print(f"INVESTIGANDO POSIBLES DUPLICACIONES EN ORDENES DE COMPRA")
print(f"{'='*100}\n")

with app.app_context():
    # Buscar las bolsas
    bolsa_chica = Producto.query.filter_by(sku="PROD-009").first()
    bolsa_grande = Producto.query.filter_by(sku="PROD-008").first()

    if not bolsa_chica or not bolsa_grande:
        print("Error: Productos no encontrados")
        exit(1)

    print("INVESTIGANDO: PROD-009 - Bolsa Chica 24x24")
    print("=" * 100)

    # Obtener todos los registros de OC para Bolsa Chica
    detalles_chica = (
        OrdenCompraDetalle.query.join(OrdenCompra)
        .filter(
            OrdenCompraDetalle.producto_id == bolsa_chica.id,
            OrdenCompra.numero.in_(ordenes_compra_reales),
        )
        .all()
    )

    print(
        f"\nTotal de registros en OrdenCompraDetalle para PROD-009: {len(detalles_chica)}\n"
    )

    if len(detalles_chica) > 0:
        cantidad_total = 0
        for detalle in detalles_chica:
            oc = OrdenCompra.query.filter_by(id=detalle.orden_compra_id).first()
            print(f"OC #{oc.numero}:")
            print(f"  - Cantidad: {detalle.cantidad}")
            print(f"  - Precio Unitario: {detalle.costo_unitario}")
            print(f"  - Creado: {detalle.creado_en}")
            print()
            cantidad_total += detalle.cantidad

        print(f"TOTAL CANTIDAD BOLSA CHICA: {cantidad_total}")

    # Obtener todos los registros de OC para Bolsa Grande
    print(f"\n\nINVESTIGANDO: PROD-008 - Bolsa Gde 40x48")
    print("=" * 100)

    detalles_grande = (
        OrdenCompraDetalle.query.join(OrdenCompra)
        .filter(
            OrdenCompraDetalle.producto_id == bolsa_grande.id,
            OrdenCompra.numero.in_(ordenes_compra_reales),
        )
        .all()
    )

    print(
        f"\nTotal de registros en OrdenCompraDetalle para PROD-008: {len(detalles_grande)}\n"
    )

    if len(detalles_grande) > 0:
        cantidad_total = 0
        for detalle in detalles_grande:
            oc = OrdenCompra.query.filter_by(id=detalle.orden_compra_id).first()
            print(f"OC #{oc.numero}:")
            print(f"  - Cantidad: {detalle.cantidad}")
            print(f"  - Precio Unitario: {detalle.costo_unitario}")
            print(f"  - Creado: {detalle.creado_en}")
            print()
            cantidad_total += detalle.cantidad

        print(f"TOTAL CANTIDAD BOLSA GRANDE: {cantidad_total}")

    # Mostrar resumen de inventario para ambas bolsas
    print(f"\n\n{'='*100}")
    print(f"COMPARACION DE DATOS")
    print(f"{'='*100}\n")

    print(f"PROD-009 (Bolsa Chica 24x24):")
    print(f"  - Stock Actual en BD: {bolsa_chica.stock_actual}")
    print(f"  - Total en OC (11 órdenes): {sum(d.cantidad for d in detalles_chica)}")
    print(
        f"  - Discrepancia: {bolsa_chica.stock_actual - sum(d.cantidad for d in detalles_chica)}"
    )

    print(f"\nPROD-008 (Bolsa Gde 40x48):")
    print(f"  - Stock Actual en BD: {bolsa_grande.stock_actual}")
    print(f"  - Total en OC (11 órdenes): {sum(d.cantidad for d in detalles_grande)}")
    print(
        f"  - Discrepancia: {bolsa_grande.stock_actual - sum(d.cantidad for d in detalles_grande)}"
    )

    # Verificar si hay registros duplicados por fecha
    print(f"\n\n{'='*100}")
    print(f"VERIFICACION DE DUPLICADOS POR FECHA Y OC")
    print(f"{'='*100}\n")

    # Agrupar por OC para Bolsa Chica
    print("PROD-009 - Agrupados por OC:\n")
    ocs_chica = {}
    for detalle in detalles_chica:
        oc = OrdenCompra.query.filter_by(id=detalle.orden_compra_id).first()
        oc_num = oc.numero
        if oc_num not in ocs_chica:
            ocs_chica[oc_num] = []
        ocs_chica[oc_num].append(detalle)

    for oc_num in sorted(ocs_chica.keys()):
        registros = ocs_chica[oc_num]
        print(
            f"{oc_num}: {len(registros)} registro(s) - Total: {sum(r.cantidad for r in registros)} unidades"
        )

    # Agrupar por OC para Bolsa Grande
    print("\n\nPROD-008 - Agrupados por OC:\n")
    ocs_grande = {}
    for detalle in detalles_grande:
        oc = OrdenCompra.query.filter_by(id=detalle.orden_compra_id).first()
        oc_num = oc.numero
        if oc_num not in ocs_grande:
            ocs_grande[oc_num] = []
        ocs_grande[oc_num].append(detalle)

    for oc_num in sorted(ocs_grande.keys()):
        registros = ocs_grande[oc_num]
        print(
            f"{oc_num}: {len(registros)} registro(s) - Total: {sum(r.cantidad for r in registros)} unidades"
        )

print(f"\n\n{'='*100}")
print(f"FIN DE LA INVESTIGACION")
print(f"{'='*100}\n")
