#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para validar que el inventario actual es correcto:
Inventario = Stock de Lotes + Entradas de Facturas - Salidas de Requisiciones

Estados reales encontrados:
- Ordenes: "Completada"
- Facturas: "Completada" (procesada_inventario=True)
- Requisiciones: "Entregada"
- Lotes: origen puede ser 'factura' o 'inicial'
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["FLASK_ENV"] = "production"

from app import app, db
from src.models.inventario import Producto, Lote
from src.models.compras import Factura, FacturaDetalle
from src.models.requisiciones import Requisicion, RequisicionDetalle


def validar_inventario():
    """Valida la consistencia del inventario"""

    with app.app_context():
        print("=" * 80)
        print("VALIDACION DE INVENTARIO - ANALISIS DETALLADO")
        print("=" * 80)
        print()

        # Obtener todos los productos
        productos = Producto.query.filter(Producto.activo == True).all()

        print(f"Total de productos activos: {len(productos)}")
        print()

        discrepancias = []
        total_stock_bd = 0
        total_stock_calculado = 0

        print("VALIDACION POR PRODUCTO:")
        print("-" * 80)
        print(
            f"{'SKU':<15} {'Nombre':<30} {'Stock BD':<12} {'Stock Calc':<12} {'Diff':<10} {'Estado'}"
        )
        print("-" * 80)

        for idx, producto in enumerate(productos):
            try:
                stock_bd = float(producto.stock_actual or 0)
                total_stock_bd += stock_bd

                # Calcular stock de lotes
                lotes = Lote.query.filter(Lote.producto_id == producto.id).all()

                stock_lotes = sum(float(l.cantidad_disponible or 0) for l in lotes)

                # Calcular entradas por facturas completadas
                entradas_factura = 0
                detalles_factura = FacturaDetalle.query.filter(
                    FacturaDetalle.producto_id == producto.id
                ).all()

                for detalle in detalles_factura:
                    factura = Factura.query.get(detalle.factura_id)
                    if (
                        factura
                        and factura.estado == "Completada"
                        and factura.procesada_inventario
                    ):
                        entradas_factura += float(detalle.cantidad or 0)

                # Calcular salidas por requisiciones entregadas
                salidas_requisicion = 0
                detalles_requisicion = RequisicionDetalle.query.filter(
                    RequisicionDetalle.producto_id == producto.id
                ).all()

                for detalle in detalles_requisicion:
                    requisicion = Requisicion.query.get(detalle.requisicion_id)
                    if requisicion and requisicion.estado == "Entregada":
                        salidas_requisicion += float(detalle.cantidad_solicitada or 0)

                # Cálculo: Stock de Lotes + Entradas Facturas - Salidas Requisiciones
                stock_calculado = stock_lotes + entradas_factura - salidas_requisicion
                total_stock_calculado += stock_calculado

                # Verificar discrepancia
                diferencia = stock_bd - stock_calculado
                es_correcto = abs(diferencia) < 0.01
                estado = "[OK]" if es_correcto else "[ERROR]"

                if not es_correcto:
                    discrepancias.append(
                        {
                            "sku": producto.sku,
                            "nombre": producto.nombre,
                            "stock_bd": stock_bd,
                            "stock_calculado": stock_calculado,
                            "diferencia": diferencia,
                            "stock_lotes": stock_lotes,
                            "entradas_factura": entradas_factura,
                            "salidas_requisicion": salidas_requisicion,
                        }
                    )

                # Mostrar solo problemas o cada 20 productos
                if not es_correcto or (idx + 1) % 20 == 0:
                    nombre_corto = producto.nombre[:27] if producto.nombre else ""
                    print(
                        f"{producto.sku:<15} {nombre_corto:<30} {stock_bd:<12.2f} {stock_calculado:<12.2f} {diferencia:<10.2f} {estado}"
                    )

            except Exception as e:
                print(f"Error procesando {producto.sku}: {str(e)}")

        print()
        print("=" * 80)
        print("RESUMEN TOTAL:")
        print("=" * 80)
        print(f"Total stock en BD:        {total_stock_bd:>15.2f}")
        print(f"Total stock calculado:    {total_stock_calculado:>15.2f}")
        print(
            f"Diferencia total:         {(total_stock_bd - total_stock_calculado):>15.2f}"
        )
        print()

        # Desglose de movimientos
        print("=" * 80)
        print("DESGLOSE DE MOVIMIENTOS TOTALES:")
        print("=" * 80)

        # Stock de lotes total
        lotes_total = Lote.query.all()
        stock_lotes_total = sum(float(l.cantidad_disponible or 0) for l in lotes_total)
        print(f"Stock en Lotes activos: {stock_lotes_total:.2f}")

        # Entradas por facturas
        entradas_factura_total = 0
        facturas_completadas = Factura.query.filter(
            Factura.estado == "Completada", Factura.procesada_inventario == True
        ).all()
        for factura in facturas_completadas:
            for detalle in factura.detalles:
                entradas_factura_total += float(detalle.cantidad or 0)
        print(
            f"Entradas por facturas (Completada, procesada): {entradas_factura_total:.2f}"
        )

        # Salidas por requisiciones
        salidas_requisicion_total = 0
        requisiciones_entregadas = Requisicion.query.filter(
            Requisicion.estado == "Entregada"
        ).all()
        for requisicion in requisiciones_entregadas:
            for detalle in requisicion.detalles:
                salidas_requisicion_total += float(detalle.cantidad_solicitada or 0)
        print(f"Salidas por requisiciones (Entregada): {salidas_requisicion_total:.2f}")

        print()
        calc_total = (
            stock_lotes_total + entradas_factura_total - salidas_requisicion_total
        )
        print(
            f"Calculo: {stock_lotes_total:.2f} + {entradas_factura_total:.2f} - {salidas_requisicion_total:.2f}"
        )
        print(f"       = {calc_total:.2f}")
        print()
        print(f"Stock BD total:           {total_stock_bd:.2f}")
        print(f"Diferencia:               {(total_stock_bd - calc_total):.2f}")

        print()
        print("=" * 80)
        print(f"RESULTADO: {len(discrepancias)} productos con discrepancias")
        print("=" * 80)

        if len(discrepancias) > 0:
            print()
            print(f"Mostrando primeros 10 errores de {len(discrepancias)}:")
            print("-" * 80)
            for i, disc in enumerate(discrepancias[:10]):
                print()
                print(f"{i+1}. Producto: {disc['sku']} - {disc['nombre']}")
                print(f"   Stock en BD:                    {disc['stock_bd']:.2f}")
                print(
                    f"   Stock calculado:                {disc['stock_calculado']:.2f}"
                )
                print(f"   Diferencia:                     {disc['diferencia']:.2f}")
                print()
                print(f"   Desglose:")
                print(f"     Stock en lotes:               {disc['stock_lotes']:.2f}")
                print(
                    f"     Entradas (facturas):         +{disc['entradas_factura']:.2f}"
                )
                print(
                    f"     Salidas (requisiciones):     -{disc['salidas_requisicion']:.2f}"
                )
                calc = (
                    disc["stock_lotes"]
                    + disc["entradas_factura"]
                    - disc["salidas_requisicion"]
                )
                print(f"     Calculado:                    {calc:.2f}")
        else:
            print()
            print("[OK] TODOS LOS PRODUCTOS TIENEN INVENTARIO CORRECTO")

        print()


if __name__ == "__main__":
    validar_inventario()
