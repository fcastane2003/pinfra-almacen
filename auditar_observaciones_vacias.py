#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para auditar movimientos sin observaciones
"""

from app import app, db
from src.models.inventario import MovimientoInventario
from src.models.requisiciones import Requisicion

with app.app_context():
    # Contar movimientos sin observaciones por tipo
    print("[*] Auditoria de Observaciones Vacías:")
    print("=" * 80)

    # ENTRADAS sin observaciones
    entradas_vacias = (
        db.session.query(MovimientoInventario)
        .filter(
            MovimientoInventario.tipo == "ENTRADA",
            (MovimientoInventario.observaciones == None)
            | (MovimientoInventario.observaciones == ""),
        )
        .count()
    )

    # SALIDAS sin observaciones
    salidas_vacias = (
        db.session.query(MovimientoInventario)
        .filter(
            MovimientoInventario.tipo == "SALIDA",
            (MovimientoInventario.observaciones == None)
            | (MovimientoInventario.observaciones == ""),
        )
        .count()
    )

    # AJUSTES sin observaciones
    ajustes_vacios = (
        db.session.query(MovimientoInventario)
        .filter(
            MovimientoInventario.tipo == "AJUSTE",
            (MovimientoInventario.observaciones == None)
            | (MovimientoInventario.observaciones == ""),
        )
        .count()
    )

    print(f"✓ ENTRADAS sin observaciones: {entradas_vacias}")
    print(f"✓ SALIDAS sin observaciones: {salidas_vacias}")
    print(f"✓ AJUSTES sin observaciones: {ajustes_vacias}")
    print(f"✓ TOTAL: {entradas_vacias + salidas_vacias + ajustes_vacios}")
    print("=" * 80)

    # Mostrar ejemplos de ENTRADAS vacías
    if entradas_vacias > 0:
        print("\n[ENTRADAS SIN OBSERVACIONES] - Primeras 10:")
        ejemplos = (
            db.session.query(MovimientoInventario)
            .filter(
                MovimientoInventario.tipo == "ENTRADA",
                (MovimientoInventario.observaciones == None)
                | (MovimientoInventario.observaciones == ""),
            )
            .limit(10)
            .all()
        )

        for m in ejemplos:
            print(
                f'  ID {m.id}: {m.producto.nombre if m.producto else "?"} | {m.cantidad} | {m.fecha}'
            )

    # Mostrar ejemplos de SALIDAS vacías
    if salidas_vacias > 0:
        print("\n[SALIDAS SIN OBSERVACIONES] - Primeras 10:")
        ejemplos = (
            db.session.query(MovimientoInventario)
            .filter(
                MovimientoInventario.tipo == "SALIDA",
                (MovimientoInventario.observaciones == None)
                | (MovimientoInventario.observaciones == ""),
            )
            .limit(10)
            .all()
        )

        for m in ejemplos:
            usuario = m.usuario.nombre if m.usuario else "?"
            print(
                f'  ID {m.id}: {m.producto.nombre if m.producto else "?"} | {m.cantidad} | {usuario} | {m.fecha}'
            )

    # Mostrar ejemplos de AJUSTES vacíos
    if ajustes_vacios > 0:
        print("\n[AJUSTES SIN OBSERVACIONES] - Primeras 10:")
        ejemplos = (
            db.session.query(MovimientoInventario)
            .filter(
                MovimientoInventario.tipo == "AJUSTE",
                (MovimientoInventario.observaciones == None)
                | (MovimientoInventario.observaciones == ""),
            )
            .limit(10)
            .all()
        )

        for m in ejemplos:
            print(
                f'  ID {m.id}: {m.producto.nombre if m.producto else "?"} | {m.cantidad} | {m.fecha}'
            )
