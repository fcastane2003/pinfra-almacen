#!/usr/bin/env python
# -*- coding: utf-8 -*-
from app import app
from src.models import db, MovimientoInventario

with app.app_context():
    entrada_mayus = (
        db.session.query(MovimientoInventario).filter_by(tipo="ENTRADA").count()
    )
    entrada_mixta = (
        db.session.query(MovimientoInventario).filter_by(tipo="Entrada").count()
    )
    todas = db.session.query(MovimientoInventario).all()

    print(f'\n{"="*70}')
    print("ANÁLISIS COMPLETO DE DUPLICADOS")
    print(f'{"="*70}\n')

    print(f"ESTADÍSTICAS GENERALES:")
    print(f"  - ENTRADA (mayúscula): {entrada_mayus}")
    print(f"  - Entrada (mixta): {entrada_mixta}")
    print(f"  - Otros tipos: {len(todas) - entrada_mayus - entrada_mixta}")
    print(f"  - TOTAL movimientos: {len(todas)}")

    # Producto 103 específico
    print(f"\n\nPRODUCTO 103 (PROD-103 - Cepillos Lava):")
    prod103 = db.session.query(MovimientoInventario).filter_by(producto_id=103).all()
    print(f"  Total registros: {len(prod103)}\n")

    for mov in sorted(prod103, key=lambda x: x.id):
        obs_text = mov.observaciones[:60] if mov.observaciones else "[VACÍO]"
        print(f"  ID {mov.id}:")
        print(f"    - Tipo: {mov.tipo}")
        print(f"    - Fecha: {mov.fecha.date()}")
        print(f"    - Cantidad: {mov.cantidad}")
        print(f"    - Costo: {mov.costo_unitario}")
        print(f"    - Observaciones: {obs_text}")
        print(f"    - Referencia: tipo={mov.referencia_tipo}, id={mov.referencia_id}")
        print()

    # Contar duplicados totales
    from collections import defaultdict

    duplicados = defaultdict(list)
    for e in (
        db.session.query(MovimientoInventario)
        .filter(
            (MovimientoInventario.tipo == "ENTRADA")
            | (MovimientoInventario.tipo == "Entrada")
        )
        .all()
    ):
        fecha = e.fecha.date() if e.fecha else None
        clave = (e.producto_id, fecha, e.cantidad, e.costo_unitario)
        duplicados[clave].append(e.id)

    dups = {k: v for k, v in duplicados.items() if len(v) > 1}
    total_dups = sum(len(ids) - 1 for ids in dups.values())

    print(f'\n{"="*70}')
    print(f"RESUMEN:")
    print(f"  - Grupos de duplicados: {len(dups)}")
    print(f"  - Total de registros duplicados (no únicos): {total_dups}")
    print(
        f"  - Registros únicos esperados: {len([ids for ids in duplicados.values() if len(ids) == 1])}"
    )
    print(f"  - Registros únicos reales después de dedup: ~{len(todas) - total_dups}")
    print(f'{"="*70}\n')
