#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Actualizar observaciones de ENTRADAS con referencias correctas
- Buscar órdenes de compra/facturas relacionadas
- Actualizar formato a: "Entrada por Factura FAC-XXXXX" o "Entrada por Orden OC-XXXXX"
"""
from app import app
from src.models import db, MovimientoInventario
from src.models.compras import OrdenCompra, Factura

with app.app_context():
    print("=" * 80)
    print("ACTUALIZACIÓN DE OBSERVACIONES DE ENTRADAS")
    print("=" * 80)

    # Buscar si hay órdenes de compra y facturas en la BD
    print("\n[PASO 1] Verificando órdenes de compra y facturas en BD...")
    ordenes = db.session.query(OrdenCompra).all()
    facturas = db.session.query(Factura).all()
    print(f"Total órdenes de compra: {len(ordenes)}")
    print(f"Total facturas: {len(facturas)}\n")

    if len(facturas) > 0:
        # Mostrar primeras 5 facturas
        print("Primeras facturas:")
        for factura in facturas[:5]:
            print(
                f"  ID: {factura.id}, Numero: {factura.numero_factura}, Orden: {factura.orden_compra_id}"
            )

    # Actualizar ENTRADAS con información de compras
    print("\n[PASO 2] Buscando ENTRADAS relacionadas con órdenes/facturas...")

    entradas = db.session.query(MovimientoInventario).filter_by(tipo="ENTRADA").all()
    print(f"Total ENTRADAS a procesar: {len(entradas)}")

    actualizadas = 0
    sin_ref = 0

    for entrada in entradas:
        # Buscar relación: referencia_tipo puede ser 'orden_compra' o 'factura'
        nueva_obs = None

        if entrada.referencia_tipo == "orden_compra" and entrada.referencia_id:
            orden = (
                db.session.query(OrdenCompra)
                .filter_by(id=entrada.referencia_id)
                .first()
            )
            if orden:
                # Buscar factura relacionada a la orden
                factura = (
                    db.session.query(Factura)
                    .filter_by(orden_compra_id=orden.id)
                    .first()
                )
                if factura:
                    nueva_obs = f"Entrada por Factura {factura.numero_factura}"
                else:
                    nueva_obs = f"Entrada por Orden {orden.numero}"

        elif entrada.referencia_tipo == "factura" and entrada.referencia_id:
            factura = (
                db.session.query(Factura).filter_by(id=entrada.referencia_id).first()
            )
            if factura:
                nueva_obs = f"Entrada por Factura {factura.numero_factura}"

        if nueva_obs and entrada.observaciones != nueva_obs:
            entrada.observaciones = nueva_obs
            actualizadas += 1
        elif not nueva_obs:
            sin_ref += 1

    print(f"\nEntradas actualizadas: {actualizadas}")
    print(f"Entradas sin referencia de compra/factura: {sin_ref}")

    if actualizadas > 0:
        print("\n[PASO 3] Guardando cambios...")
        db.session.commit()
        print("[OK] Cambios guardados")

    # RESUMEN
    print(f"\n" + "=" * 80)
    print("RESUMEN FINAL DE OBSERVACIONES ENTRADAS")
    print("=" * 80)

    entradas = db.session.query(MovimientoInventario).filter_by(tipo="ENTRADA").all()

    # Agrupar por tipo de observación
    obs_types = {}
    for entrada in entradas:
        obs = entrada.observaciones or "(VACÍO)"
        if "Factura" in obs:
            key = "Con Factura"
        elif "Orden" in obs:
            key = "Con Orden Compra"
        else:
            key = "Otros"

        obs_types[key] = obs_types.get(key, 0) + 1

    print("\nDistribución de observaciones:")
    for tipo, count in sorted(obs_types.items()):
        print(f"  - {tipo}: {count}")

    print(f"\nTotal ENTRADAS: {len(entradas)}")
    con_obs = sum(1 for e in entradas if e.observaciones and e.observaciones.strip())
    print(
        f"Con observaciones completas: {con_obs}/{len(entradas)} ({100*con_obs/len(entradas):.1f}%)"
    )

    print("=" * 80)
