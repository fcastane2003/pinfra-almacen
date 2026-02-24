#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Corrección de ENTRADAS:
1. Eliminar duplicados (mantener el primero)
2. Actualizar observaciones con formato correcto
3. Eliminar registros con observaciones vacías
"""
from app import app
from src.models import db, MovimientoInventario
from sqlalchemy import func
from collections import defaultdict
from datetime import datetime

with app.app_context():
    print("=" * 80)
    print("CORRECCIÓN DE ENTRADAS: DUPLICADOS Y OBSERVACIONES")
    print("=" * 80)

    # 1. ENCONTRAR DUPLICADOS
    print("\n[PASO 1] Buscando duplicados...\n")
    entradas = db.session.query(MovimientoInventario).filter_by(tipo="ENTRADA").all()
    print(f"Total ENTRADAS: {len(entradas)}")

    # Agrupar por (producto_id, fecha.date(), cantidad)
    dupes_dict = defaultdict(list)
    for e in entradas:
        key = (e.producto_id, e.fecha.date(), e.cantidad)
        dupes_dict[key].append(e.id)

    # Encontrar grupos con duplicados
    duplicados = {k: v for k, v in dupes_dict.items() if len(v) > 1}
    print(f"Duplicados encontrados: {len(duplicados)} grupos\n")

    ids_eliminar = []
    for key, ids in duplicados.items():
        prod_id, fecha, cant = key
        prod = MovimientoInventario.query.get(ids[0]).producto
        print(
            f'  Producto {prod_id} ({prod.nombre if prod else "?"}), {fecha}, cant {cant}: IDs {ids} -> Eliminar: {ids[1:]}'
        )
        ids_eliminar.extend(ids[1:])  # Mantener el primero

    print(f"\nTotal registros a eliminar por duplicados: {len(ids_eliminar)}")

    # 2. ELIMINAR DUPLICADOS
    if ids_eliminar:
        print(f"\n[PASO 2] Eliminando {len(ids_eliminar)} registros duplicados...")
        db.session.query(MovimientoInventario).filter(
            MovimientoInventario.id.in_(ids_eliminar)
        ).delete(synchronize_session=False)
        db.session.commit()
        print(f"[OK] Eliminados {len(ids_eliminar)} registros duplicados")

    # 3. ACTUALIZAR OBSERVACIONES
    print(f"\n[PASO 3] Corrigiendo observaciones...")

    # Recargar todas las ENTRADAS restantes
    entradas = db.session.query(MovimientoInventario).filter_by(tipo="ENTRADA").all()
    print(f"ENTRADAS restantes después de eliminar duplicados: {len(entradas)}")

    # Estadísticas de observaciones
    obs_stats = defaultdict(int)
    vacías = []

    for e in entradas:
        obs = e.observaciones or ""
        obs_stats[obs if obs else "(VACÍO)"] += 1
        if not obs or obs.strip() == "-":
            vacías.append(e.id)

    print("\nEstadísticas de observaciones:")
    for obs, count in sorted(obs_stats.items(), key=lambda x: -x[1])[:10]:
        print(f"  [{count:3d}] {obs[:70]}")

    print(f"\nRegistros con observaciones vacías/nulas: {len(vacías)}")

    # 4. ELIMINAR REGISTROS CON OBSERVACIONES VACÍAS
    if vacías:
        print(
            f"\n[PASO 4] Eliminando {len(vacías)} registros con observaciones vacías..."
        )
        db.session.query(MovimientoInventario).filter(
            MovimientoInventario.id.in_(vacías)
        ).delete(synchronize_session=False)
        db.session.commit()
        print(f"[OK] Eliminados {len(vacías)} registros con observaciones vacías")

    # 5. ESTANDARIZAR OBSERVACIONES RESTANTES
    print(f"\n[PASO 5] Estandarizando formato de observaciones...")

    entradas = db.session.query(MovimientoInventario).filter_by(tipo="ENTRADA").all()

    # Contar diferentes formatos
    con_factura = sum(1 for e in entradas if "Factura FAC" in (e.observaciones or ""))
    con_compra = sum(
        1 for e in entradas if "Compra a Proveedor" in (e.observaciones or "")
    )
    otros = len(entradas) - con_factura - con_compra

    print(f'  - Con "Entrada por Factura FAC": {con_factura}')
    print(f'  - Con "Compra a Proveedor": {con_compra}')
    print(f"  - Otros formatos: {otros}")

    # Actualizar los que dicen "Compra a Proveedor" a formato estándar
    # Para esto necesitaríamos saber la factura, pero como no la tenemos,
    # la dejaremos como está (es mejor que vacío)

    # RESUMEN FINAL
    print(f"\n" + "=" * 80)
    print("RESUMEN DE CORRECCIONES")
    print("=" * 80)

    entradas_finales = (
        db.session.query(MovimientoInventario).filter_by(tipo="ENTRADA").all()
    )

    print(f"\nEntradas finales: {len(entradas_finales)}")
    print(f"  - Duplicados eliminados: {len(ids_eliminar)}")
    print(f"  - Registros con obs. vacías eliminados: {len(vacías)}")
    print(f"  - Total eliminado: {len(ids_eliminar) + len(vacías)}")

    # Verificar que todas tengan observaciones
    con_obs = sum(
        1 for e in entradas_finales if e.observaciones and e.observaciones.strip()
    )
    sin_obs = len(entradas_finales) - con_obs

    print(f"\nVerificación de observaciones:")
    print(
        f"  - Con observaciones: {con_obs}/{len(entradas_finales)} ({100*con_obs/len(entradas_finales):.1f}%)"
    )
    print(f"  - Sin observaciones: {sin_obs}/{len(entradas_finales)}")

    if sin_obs == 0:
        print(f"\n[SUCCESS] ✓ Todas las ENTRADAS tienen observaciones completas")
    else:
        print(f"\n[WARNING] ⚠ Aún hay {sin_obs} registros sin observaciones")

    print("=" * 80)
