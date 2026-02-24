#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
LIMPIEZA EXHAUSTIVA DE DUPLICADOS Y NORMALIZACIÓN
Corrige todos los problemas de duplicación en ENTRADAS
"""
from app import app
from src.models import db, MovimientoInventario
from collections import defaultdict
from datetime import datetime

with app.app_context():
    print("\n" + "=" * 80)
    print("LIMPIEZA Y NORMALIZACIÓN DE ENTRADAS - FASE CRÍTICA")
    print("=" * 80)

    # Paso 1: Obtener todas las ENTRADAS (ambas variantes)
    print("\n[PASO 1] Identificando todos los registros...")
    entradas_mayus = (
        db.session.query(MovimientoInventario).filter_by(tipo="ENTRADA").all()
    )
    entradas_mixta = (
        db.session.query(MovimientoInventario).filter_by(tipo="Entrada").all()
    )

    print(f"  - ENTRADA (mayúscula): {len(entradas_mayus)}")
    print(f"  - Entrada (mixta): {len(entradas_mixta)}")
    print(f"  - Total: {len(entradas_mayus) + len(entradas_mixta)}")

    # Paso 2: Agrupar por (producto, cantidad, costo_unitario) para encontrar duplicados REALES
    print("\n[PASO 2] Detectando duplicados (mismo producto, cantidad, costo)...")

    duplicados = defaultdict(list)
    all_entradas = entradas_mayus + entradas_mixta

    for entrada in all_entradas:
        # Clave sin fecha (porque puede variar)
        clave = (
            entrada.producto_id,
            entrada.cantidad,
            round(entrada.costo_unitario or 0, 2),
        )
        duplicados[clave].append(
            {
                "id": entrada.id,
                "tipo": entrada.tipo,
                "fecha": entrada.fecha.date() if entrada.fecha else None,
                "observaciones": entrada.observaciones,
                "referencia_tipo": entrada.referencia_tipo,
                "referencia_id": entrada.referencia_id,
                "creado_en": entrada.creado_en,
            }
        )

    # Encontrar grupos con múltiples registros
    grupos_dup = {k: v for k, v in duplicados.items() if len(v) > 1}

    print(f"\nGrupos con duplicados: {len(grupos_dup)}")
    total_dup_records = sum(len(v) - 1 for v in grupos_dup.values())
    print(f"Total de registros duplicados: {total_dup_records}")

    # Paso 3: Estrategia de eliminación
    print("\n[PASO 3] Preparando eliminación de duplicados...")
    ids_a_eliminar = []

    for clave, registros in grupos_dup.items():
        # Ordenar: primero por si tiene observaciones completas, luego por creado_en más reciente
        registros_ordenados = sorted(
            registros,
            key=lambda x: (
                -(
                    1 if x["observaciones"] and "Factura" in x["observaciones"] else 0
                ),  # Con referencia primero
                -(
                    1
                    if x["observaciones"] is not None and x["observaciones"].strip()
                    else 0
                ),  # Con obs segundo
                -(
                    x["creado_en"].timestamp() if x["creado_en"] else 0
                ),  # Más reciente tercero
            ),
        )

        # Mantener el primero (mejor), eliminar el resto
        mantener = registros_ordenados[0]
        eliminar = registros_ordenados[1:]

        for reg in eliminar:
            ids_a_eliminar.append(reg["id"])

        if len(grupos_dup) <= 5:  # Mostrar primeros 5 grupos
            print(f"\n  Grupo PROD-{clave[0]}, Cant={clave[1]}, Costo={clave[2]}:")
            print(
                f"    - MANTENER: ID {mantener['id']} (Obs: {(mantener['observaciones'] or '')[:40]})"
            )
            for reg in eliminar:
                print(
                    f"    - ELIMINAR: ID {reg['id']} (Obs: {(reg['observaciones'] or '')[:40]})"
                )

    # Paso 4: Ejecutar eliminación
    print(f"\n[PASO 4] Eliminando {len(ids_a_eliminar)} registros duplicados...")

    if ids_a_eliminar:
        entradas_eliminar = (
            db.session.query(MovimientoInventario)
            .filter(MovimientoInventario.id.in_(ids_a_eliminar))
            .delete(synchronize_session=False)
        )

        db.session.commit()
        print(f"  [OK] Eliminados {entradas_eliminar} registros")
    else:
        print("  No hay registros para eliminar")

    # Paso 5: Normalizar tipo a "ENTRADA"
    print("\n[PASO 5] Normalizando tipo de 'Entrada' a 'ENTRADA'...")

    cambios = (
        db.session.query(MovimientoInventario)
        .filter_by(tipo="Entrada")
        .update({MovimientoInventario.tipo: "ENTRADA"}, synchronize_session=False)
    )

    db.session.commit()
    print(f"  [OK] Normalizados {cambios} registros")

    # Paso 6: Verificación final
    print("\n[PASO 6] Verificación final...")

    entrada_mayus_final = (
        db.session.query(MovimientoInventario).filter_by(tipo="ENTRADA").count()
    )
    entrada_mixta_final = (
        db.session.query(MovimientoInventario).filter_by(tipo="Entrada").count()
    )

    print(f"  - ENTRADA (mayúscula) final: {entrada_mayus_final}")
    print(f"  - Entrada (mixta) final: {entrada_mixta_final}")

    # Verificar específicamente PROD-103
    prod103 = db.session.query(MovimientoInventario).filter_by(producto_id=103).all()
    print(f"  - PROD-103 registros: {len(prod103)}")

    print("\n" + "=" * 80)
    if entrada_mixta_final == 0:
        print("✓ [SUCCESS] Limpieza completada - Sin inconsistencias")
    else:
        print("⚠ [WARNING] Aún hay registros con tipo inconsistente")
    print("=" * 80 + "\n")
