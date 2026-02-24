#!/usr/bin/env python
# -*- coding: utf-8 -*-

from app import app, db
from src.models.inventario import MovimientoInventario

with app.app_context():
    # Verificar observaciones inconsistentes
    problema = (
        db.session.query(MovimientoInventario)
        .filter(
            (MovimientoInventario.observaciones.like("%Entrega por%"))
            | (MovimientoInventario.observaciones.like("%Correccion automatica%"))
        )
        .count()
    )

    sin_formato = (
        db.session.query(MovimientoInventario)
        .filter(
            MovimientoInventario.tipo == "SALIDA",
            ~MovimientoInventario.observaciones.like("Salida por Requisición%"),
        )
        .count()
    )

    total_salida = (
        db.session.query(MovimientoInventario)
        .filter(MovimientoInventario.tipo == "SALIDA")
        .count()
    )

    # Contar por estado
    null_count = (
        db.session.query(MovimientoInventario)
        .filter(
            MovimientoInventario.tipo == "SALIDA",
            MovimientoInventario.observaciones == None,
        )
        .count()
    )

    correcto = (
        db.session.query(MovimientoInventario)
        .filter(
            MovimientoInventario.tipo == "SALIDA",
            MovimientoInventario.observaciones.like("Salida por Requisición%"),
        )
        .count()
    )

    print("[*] Validacion final de observaciones:")
    print(f'✓ Observaciones con "Entrega por" o "Correccion": {problema}')
    print(f"✓ SALIDA sin formato correcto: {sin_formato}")
    print(f"✓ Total SALIDA movimientos: {total_salida}")
    print(f"✓ SALIDA con formato correcto: {correcto}")
    print(f"✓ SALIDA con NULL observaciones: {null_count}")
    print(f"")
    if problema == 0:
        print("✓✓✓ EXCELENTE: NO quedan observaciones inconsistentes")
    else:
        print(f"⚠ ADVERTENCIA: Quedan {problema} observaciones por corregir")
