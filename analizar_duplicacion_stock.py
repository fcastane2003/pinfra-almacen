#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Analizar duplicación de stock y compararla con PDF de referencia
"""

import os
import sys
import json
from decimal import Decimal
from pathlib import Path
from app import create_app
from src.models import db
from src.models.inventario import Producto, MovimientoInventario
from src.models.compras import Factura, FacturaDetalle

# Crear contexto
app = create_app()


def extract_pdf_data(pdf_path):
    """Extraer datos del PDF de inventario"""
    print(f"\n📄 Extrayendo datos de: {pdf_path}")

    data = {}
    try:
        with open(pdf_path, "rb") as file:
            pdf = PyPDF2.PdfReader(file)
            print(f"   Total páginas: {len(pdf.pages)}")

            for page_num, page in enumerate(pdf.pages):
                text = page.extract_text()
                print(f"   Página {page_num + 1}: {len(text)} caracteres")
                print(f"   Primeros 200 chars: {text[:200]}")

    except Exception as e:
        print(f"   ERROR al leer PDF: {e}")

    return data


def analyze_fac_inicial():
    """Analizar FAC-INICIAL en base de datos"""
    print("\n📊 Analizando FAC-INICIAL en BD:")

    with app.app_context():
        fac_inicial = Factura.query.filter_by(numero="FAC-INICIAL").first()

        if not fac_inicial:
            print("   ERROR: FAC-INICIAL no encontrada")
            return None

        print(f"   ID: {fac_inicial.id}")
        print(f"   Estado: {fac_inicial.estado}")
        print(f"   Procesada Inventario: {fac_inicial.procesada_inventario}")
        print(f"   Total detalles: {len(fac_inicial.detalles)}")

        # Analizar detalles
        print("\n   Detalles de FAC-INICIAL (primeros 10):")
        detalles_data = []
        for i, detalle in enumerate(fac_inicial.detalles[:10]):
            producto = Producto.query.get(detalle.producto_id)
            print(
                f"   [{i+1}] {producto.sku}: Detalle={detalle.cantidad} | Stock_actual={producto.stock_actual}"
            )

            detalles_data.append(
                {
                    "sku": producto.sku,
                    "nombre": producto.nombre,
                    "detalle_cantidad": float(detalle.cantidad),
                    "stock_actual": float(producto.stock_actual),
                }
            )

        # Resumen
        print(f"\n   Resumen de todos los {len(fac_inicial.detalles)} detalles:")
        total_detalle = sum(float(d.cantidad) for d in fac_inicial.detalles)
        print(f"   Total cantidad en detalles: {total_detalle}")

        # Movimientos
        movimientos = MovimientoInventario.query.filter_by(
            referencia_tipo="factura", referencia_id=fac_inicial.id
        ).all()

        print(f"\n   Movimientos asociados: {len(movimientos)}")
        if movimientos:
            total_mov = sum(float(m.cantidad) for m in movimientos)
            print(f"   Total cantidad en movimientos: {total_mov}")

            # Verificar si son iguales
            if abs(total_detalle - total_mov) < 0.01:
                print(
                    "   ✓ Detalles y movimientos son IGUALES (sin duplicación en movimientos)"
                )
            else:
                print(
                    f"   ✗ DISCREPANCIA: Detalles={total_detalle}, Movimientos={total_mov}"
                )

        return {
            "fac_inicial_id": fac_inicial.id,
            "detalles": detalles_data,
            "total_cantidad_detalles": total_detalle,
            "cantidad_movimientos": len(movimientos),
            "total_cantidad_movimientos": (
                sum(float(m.cantidad) for m in movimientos) if movimientos else 0
            ),
        }


def compare_stock_levels():
    """Comparar stock actual vs lo esperado"""
    print("\n📈 Comparando stock actual vs fórmula esperada:")
    print("(STOCK_FINAL = INICIAL + COMPRAS - REQUISICIONES)")

    with app.app_context():
        productos = Producto.query.limit(10).all()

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

            # Compras (otras Entradas)
            compras = (
                db.session.query(db.func.sum(MovimientoInventario.cantidad))
                .filter(
                    MovimientoInventario.producto_id == prod.id,
                    MovimientoInventario.tipo == "Entrada",
                    (MovimientoInventario.referencia_tipo != "factura")
                    | (MovimientoInventario.referencia_id != 10),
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

            print(f"\n   {prod.sku} ({prod.nombre[:30]})")
            print(f"      Stock_inicial: {stock_inicial}")
            print(f"      Compras: {compras or 0}")
            print(f"      Requisiciones: {requisiciones or 0}")
            print(f"      Stock esperado: {stock_esperado}")
            print(f"      Stock actual: {stock_actual}")
            print(f"      Diferencia: {diferencia}")

            if abs(diferencia) > 0.01:
                print(f"      ⚠️  INCONSISTENCIA")


if __name__ == "__main__":
    # Buscar PDF
    pdf_candidates = [
        Path.home() / "Downloads" / "Inventario_20260110_205429.pdf",
        Path.home() / "Downloads" / "INVENTARIO_2025.pdf",
        Path.home() / "Downloads" / "Inventario.pdf",
    ]

    pdf_path = None
    for candidate in pdf_candidates:
        if candidate.exists():
            pdf_path = candidate
            print(f"✓ PDF encontrado: {pdf_path}")
            break

    if not pdf_path:
        print("⚠️  No se encontró el PDF de inventario")
    else:
        # Intentar extraer datos
        pdf_data = extract_pdf_data(str(pdf_path))

    # Analizar base de datos
    fac_data = analyze_fac_inicial()

    # Comparar
    compare_stock_levels()

    print("\n✅ Análisis completado")
