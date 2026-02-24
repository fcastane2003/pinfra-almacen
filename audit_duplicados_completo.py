#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
AUDITORÍA EXHAUSTIVA DE DUPLICADOS
Análisis completo de registros duplicados en MovimientoInventario
"""
from app import app
from src.models import db, MovimientoInventario
from collections import defaultdict
from datetime import datetime

with app.app_context():
    print("=" * 100)
    print("AUDITORÍA EXHAUSTIVA DE DUPLICADOS EN MOVIMIENTOS DE INVENTARIO")
    print("=" * 100)

    # Obtener TODAS las ENTRADAS
    print("\n[PASO 1] Cargando TODAS las ENTRADAS...")
    entradas = (
        db.session.query(MovimientoInventario)
        .filter(
            (MovimientoInventario.tipo == "ENTRADA")
            | (MovimientoInventario.tipo == "Entrada")
        )
        .all()
    )

    print(
        f"Total de ENTRADAS encontradas (incluyendo diferentes variantes): {len(entradas)}"
    )

    # Estadísticas de tipos
    tipos_entradas = defaultdict(int)
    for entrada in entradas:
        tipos_entradas[entrada.tipo] += 1

    print(f"\nDistribución de tipos encontrados:")
    for tipo, count in tipos_entradas.items():
        print(f"  - '{tipo}': {count}")

    # Buscar duplicados por (producto_id, fecha, cantidad, costo_unitario)
    print("\n[PASO 2] Analizando duplicados...")
    duplicados_dict = defaultdict(list)

    for entrada in entradas:
        # Normalizar la fecha
        fecha_normalizada = entrada.fecha.date() if entrada.fecha else None

        # Clave de duplicado
        clave = (
            entrada.producto_id,
            fecha_normalizada,
            entrada.cantidad,
            entrada.costo_unitario,
        )

        duplicados_dict[clave].append(entrada)

    # Encontrar grupos con más de 1 registro
    grupos_duplicados = {k: v for k, v in duplicados_dict.items() if len(v) > 1}

    print(f"\nGrupos de duplicados encontrados: {len(grupos_duplicados)}")

    if grupos_duplicados:
        print("\n[DETALLES DE DUPLICADOS]")
        print("-" * 100)

        total_duplicados = 0
        for idx, (clave, grupo) in enumerate(grupos_duplicados.items(), 1):
            producto_id, fecha, cantidad, costo = clave
            total_duplicados += len(grupo)

            print(
                f"\nGrupo {idx}: Producto {producto_id}, Fecha {fecha}, Cantidad {cantidad}"
            )
            print(f"  - Total de copias: {len(grupo)}")
            print(f"  - IDs de registros duplicados:")

            for entrada in grupo:
                print(f"    ID: {entrada.id}")
                print(f"      - Tipo: '{entrada.tipo}'")
                print(f"      - Observaciones: '{entrada.observaciones}'")
                print(
                    f"      - Referencia: tipo='{entrada.referencia_tipo}', id={entrada.referencia_id}"
                )
                print(f"      - Creado: {entrada.creado_en}")
                print()

        print("-" * 100)
        print(f"Total de registros duplicados: {total_duplicados}")
    else:
        print("\n✓ No se encontraron duplicados claros")

    # Análisis detallado por producto
    print("\n[PASO 3] Análisis por producto...")
    productos_dict = defaultdict(list)
    for entrada in entradas:
        productos_dict[entrada.producto_id].append(entrada)

    productos_con_multiples = {k: v for k, v in productos_dict.items() if len(v) > 1}

    print(f"\nProductos con múltiples ENTRADAS: {len(productos_con_multiples)}")

    if productos_con_multiples:
        print("\nProductos problemáticos (más de 1 ENTRADA):")
        for producto_id, grupo in sorted(productos_con_multiples.items()):
            print(f"\nPROD-{producto_id}: {len(grupo)} ENTRADAS")
            for entrada in sorted(grupo, key=lambda x: x.id):
                print(
                    f"  ID {entrada.id}: {entrada.fecha.date()} - {entrada.cantidad} unid - Obs: '{entrada.observaciones}'"
                )

    # Inconsistencias de tipo
    print("\n[PASO 4] Verificando inconsistencias de tipo...")

    inconsistencias = defaultdict(list)
    for producto_id, grupo in productos_con_multiples.items():
        tipos = set(e.tipo for e in grupo)
        if len(tipos) > 1:
            inconsistencias[producto_id] = (tipos, grupo)

    if inconsistencias:
        print(f"\nProductos con tipos inconsistentes: {len(inconsistencias)}")
        for producto_id, (tipos, grupo) in inconsistencias.items():
            print(f"\nPROD-{producto_id}:")
            print(f"  - Tipos diferentes encontrados: {tipos}")
            for entrada in grupo:
                print(f"    ID {entrada.id}: tipo='{entrada.tipo}'")
    else:
        print("✓ No hay inconsistencias de tipo")

    # Resumen final
    print("\n" + "=" * 100)
    print("RESUMEN FINAL")
    print("=" * 100)

    print(f"\nTotal de ENTRADAS (todas las variantes): {len(entradas)}")
    print(f"Tipo='ENTRADA' (mayúscula): {tipos_entradas.get('ENTRADA', 0)}")
    print(f"Tipo='Entrada' (mixta): {tipos_entradas.get('Entrada', 0)}")
    print(f"Grupos de duplicados: {len(grupos_duplicados)}")
    print(f"Productos afectados: {len(productos_con_multiples)}")
    print(f"Inconsistencias de tipo: {len(inconsistencias)}")

    # Recomendaciones
    print("\n[RECOMENDACIONES]")
    if grupos_duplicados or inconsistencias:
        print("✗ Hay duplicados que deben ser eliminados")
        print("✗ Hay inconsistencias de tipo que deben normalizarse")
        print("\nPasos recomendados:")
        print("1. Normalizar tipo a 'ENTRADA' (mayúsculas)")
        print(
            "2. Eliminar registros duplicados (mantener el más reciente o el que tenga referencia)"
        )
        print("3. Verificar observaciones consistentes")
    else:
        print("✓ No hay duplicados detectados")

    print("\n" + "=" * 100)
