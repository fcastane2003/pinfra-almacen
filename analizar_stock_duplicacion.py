#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Analizar duplicación de stock - NUEVA VERSION
FORMULA: STOCK_FINAL = STOCK_INICIAL + COMPRAS - REQUISICIONES
"""

import json
from decimal import Decimal
from pathlib import Path
from app import create_app
from src.models import db
from src.models.inventario import Producto, MovimientoInventario
from src.models.compras import Factura, FacturaDetalle


def analyze_fac_inicial():
    """Analizar FAC-INICIAL en base de datos"""
    print("\n" + "=" * 100)
    print("ANÁLISIS DE FAC-INICIAL")
    print("=" * 100)

    app = create_app()

    with app.app_context():
        fac_inicial = Factura.query.filter_by(numero="FAC-INICIAL").first()

        if not fac_inicial:
            print("❌ ERROR: FAC-INICIAL no encontrada")
            return None

        print(f"\n✓ FAC-INICIAL encontrada:")
        print(f"  ID: {fac_inicial.id}")
        print(f"  Estado: {fac_inicial.estado}")
        print(f"  Procesada Inventario: {fac_inicial.procesada_inventario}")
        print(f"  Total detalles: {len(fac_inicial.detalles)}")

        # Analizar detalles
        print(f"\n  Detalles de FAC-INICIAL (primeros 15):")
        print(
            f"  {'SKU':<20} {'Producto':<40} {'Detalle Qty':<15} {'Stock Actual':<15} {'Duplicado?':<10}"
        )
        print(f"  {'-'*20} {'-'*40} {'-'*15} {'-'*15} {'-'*10}")

        duplicados = []
        detalles_data = []

        for i, detalle in enumerate(fac_inicial.detalles):
            if i >= 15:
                break

            producto = Producto.query.get(detalle.producto_id)
            detalle_qty = float(detalle.cantidad)
            stock_actual = float(producto.stock_actual)

            # Comprobar duplicación: si stock_actual == 2 * detalle_cantidad
            es_duplicado = abs(stock_actual - (2 * detalle_qty)) < 0.01
            duplicado_mark = "⚠️  DUPLICADO" if es_duplicado else "✓ OK"

            print(
                f"  {producto.sku:<20} {producto.nombre[:40]:<40} {detalle_qty:<15.2f} {stock_actual:<15.2f} {duplicado_mark:<10}"
            )

            if es_duplicado:
                duplicados.append(
                    {
                        "sku": producto.sku,
                        "nombre": producto.nombre,
                        "detalle": detalle_qty,
                        "stock_actual": stock_actual,
                        "esperado": detalle_qty,
                    }
                )

            detalles_data.append(
                {
                    "sku": producto.sku,
                    "nombre": producto.nombre,
                    "detalle_cantidad": detalle_qty,
                    "stock_actual": stock_actual,
                    "es_duplicado": es_duplicado,
                }
            )

        # Resumen
        total_detalles = sum(float(d.cantidad) for d in fac_inicial.detalles)
        total_stock = sum(
            float(p.stock_actual) for p in db.session.query(Producto).all()
        )

        print(f"\n  📊 RESUMEN:")
        print(f"     Total cantidad en FAC-INICIAL detalles: {total_detalles}")
        print(f"     Total stock_actual en todos los productos: {total_stock}")
        relacion = total_stock / total_detalles if total_detalles > 0 else 0
        print(f"     Relación stock/detalles: {relacion:.2f}x")

        if relacion > 1.5:
            print(f"     ⚠️  ADVERTENCIA: Stock parece estar DUPLICADO")

        # Movimientos
        movimientos = MovimientoInventario.query.filter_by(
            referencia_tipo="factura", referencia_id=fac_inicial.id
        ).all()

        print(
            f"\n  Movimientos de inventario asociados a FAC-INICIAL: {len(movimientos)}"
        )
        if movimientos:
            total_mov = sum(float(m.cantidad) for m in movimientos)
            print(f"  Total cantidad en movimientos: {total_mov}")

            # Verificar si son iguales
            if abs(total_detalles - total_mov) < 0.01:
                print(
                    f"  ✓ Detalles y movimientos son IGUALES (sin duplicación en movimientos)"
                )
            else:
                print(
                    f"  ⚠️  DISCREPANCIA: Detalles={total_detalles}, Movimientos={total_mov}"
                )

        return {
            "fac_inicial_id": fac_inicial.id,
            "detalles": detalles_data,
            "total_cantidad_detalles": total_detalles,
            "cantidad_movimientos": len(movimientos),
            "duplicados_encontrados": len(duplicados),
            "duplicados": duplicados,
        }


def compare_stock_levels():
    """Comparar stock actual vs lo esperado según fórmula"""
    print("\n" + "=" * 100)
    print(
        "VALIDACIÓN DE FÓRMULA: STOCK_FINAL = STOCK_INICIAL + COMPRAS - REQUISICIONES"
    )
    print("=" * 100)

    app = create_app()

    with app.app_context():
        productos = Producto.query.limit(15).all()

        inconsistencias = []

        print(
            f"\n  {'SKU':<20} {'Stock Inicial':<15} {'Compras':<15} {'Requisiciones':<15} {'Esperado':<15} {'Actual':<15} {'Diferencia':<15} {'Estado':<15}"
        )
        print(
            f"  {'-'*20} {'-'*15} {'-'*15} {'-'*15} {'-'*15} {'-'*15} {'-'*15} {'-'*15}"
        )

        for prod in productos:
            # Obtener movimiento inicial (Entrada de FAC-INICIAL)
            mov_inicial = (
                MovimientoInventario.query.filter(
                    MovimientoInventario.producto_id == prod.id,
                    MovimientoInventario.tipo == "Entrada",
                    MovimientoInventario.referencia_tipo == "factura",
                )
                .order_by(MovimientoInventario.fecha.asc())
                .first()
            )

            stock_inicial = float(mov_inicial.cantidad) if mov_inicial else 0

            # Compras (otras Entradas que no sean FAC-INICIAL)
            compras = (
                db.session.query(db.func.sum(MovimientoInventario.cantidad))
                .filter(
                    MovimientoInventario.producto_id == prod.id,
                    MovimientoInventario.tipo == "Entrada",
                    ~(
                        (MovimientoInventario.referencia_tipo == "factura")
                        & (MovimientoInventario.referencia_id == 10)
                    ),
                )
                .scalar()
                or 0
            )

            # Requisiciones entregadas (Salidas)
            requisiciones = (
                db.session.query(db.func.sum(MovimientoInventario.cantidad))
                .filter(
                    MovimientoInventario.producto_id == prod.id,
                    MovimientoInventario.tipo == "Salida",
                )
                .scalar()
                or 0
            )

            stock_esperado = (
                float(stock_inicial) + float(compras or 0) - float(requisiciones or 0)
            )
            stock_actual = float(prod.stock_actual)

            diferencia = stock_actual - stock_esperado

            # Determinar estado
            if abs(diferencia) < 0.01:
                estado = "✓ OK"
            elif abs(diferencia - stock_inicial) < 0.01:  # Duplicación perfecta
                estado = "⚠️  DUPLICADO"
                inconsistencias.append(
                    {
                        "sku": prod.sku,
                        "tipo": "DUPLICADO",
                        "diferencia": diferencia,
                        "esperado": stock_esperado,
                        "actual": stock_actual,
                    }
                )
            else:
                estado = "❌ ERROR"
                inconsistencias.append(
                    {
                        "sku": prod.sku,
                        "tipo": "INCONSISTENCIA",
                        "diferencia": diferencia,
                        "esperado": stock_esperado,
                        "actual": stock_actual,
                    }
                )

            print(
                f"  {prod.sku:<20} {stock_inicial:<15.2f} {float(compras or 0):<15.2f} {float(requisiciones or 0):<15.2f} {stock_esperado:<15.2f} {stock_actual:<15.2f} {diferencia:<15.2f} {estado:<15}"
            )

        print(f"\n  📌 INCONSISTENCIAS ENCONTRADAS: {len(inconsistencias)}")
        for inc in inconsistencias:
            print(
                f"     - {inc['sku']}: {inc['tipo']} (Diferencia: {inc['diferencia']:.2f})"
            )

        return inconsistencias


def main():
    """Función principal"""
    print("\n" + "█" * 100)
    print("█" + " " * 98 + "█")
    print("█" + " ANÁLISIS DE DUPLICACIÓN DE STOCK ".center(98) + "█")
    print("█" + " " * 98 + "█")
    print("█" * 100)

    # Analizar FAC-INICIAL
    fac_data = analyze_fac_inicial()

    if fac_data and fac_data["duplicados_encontrados"] > 0:
        print(f"\n⚠️  PROBLEMA IDENTIFICADO:")
        print(
            f"   Se encontraron {fac_data['duplicados_encontrados']} productos con stock DUPLICADO"
        )
        print(f"\n   Productos duplicados (primeros 5):")
        for dup in fac_data["duplicados"][:5]:
            print(
                f"   - {dup['sku']}: Debería ser {dup['esperado']}, pero está en {dup['stock_actual']}"
            )

    # Comparar niveles de stock
    inconsistencias = compare_stock_levels()

    print("\n" + "█" * 100)
    print("✅ ANÁLISIS COMPLETADO")
    print("█" * 100)


if __name__ == "__main__":
    main()
