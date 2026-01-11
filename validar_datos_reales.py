#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Validacion de datos REALES del sistema:
- 74 productos iniciales
- 30 productos nuevos (de ordenes/facturas)
- 9 ordenes de compra/facturas = $94,927.15
- 77 requisiciones
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["FLASK_ENV"] = "production"

from app import app, db
from src.models.compras import OrdenCompra, Factura, FacturaDetalle
from src.models.requisiciones import Requisicion
from src.models.inventario import Producto, Lote


def validar_datos():
    """Valida los datos reales del sistema"""

    with app.app_context():
        print("=" * 80)
        print("VALIDACION DE DATOS REALES DEL SISTEMA")
        print("=" * 80)
        print()

        # ============================================================
        # 1. VALIDAR PRODUCTOS
        # ============================================================
        print("1. VALIDACION DE PRODUCTOS")
        print("-" * 80)

        todos_productos = Producto.query.filter(Producto.activo == True).all()
        total_productos = len(todos_productos)

        print(f"Total de productos: {total_productos} (esperado: 104)")

        # Contar productos con stock inicial (lotes origen 'inicial')
        productos_con_lote_inicial = set()
        lotes_iniciales = Lote.query.filter(Lote.origen == "inicial").all()
        for lote in lotes_iniciales:
            productos_con_lote_inicial.add(lote.producto_id)

        productos_iniciales = len(productos_con_lote_inicial)
        print(f"Productos con stock inicial: {productos_iniciales} (esperado: 74)")

        # Productos nuevos (solo con entradas de facturas, sin stock inicial)
        productos_nuevos = 0
        for producto in todos_productos:
            tiene_lote_inicial = producto.id in productos_con_lote_inicial
            tiene_factura = (
                FacturaDetalle.query.filter(
                    FacturaDetalle.producto_id == producto.id
                ).first()
                is not None
            )

            if not tiene_lote_inicial and tiene_factura:
                productos_nuevos += 1

        print(
            f"Productos nuevos (de ordenes/facturas): {productos_nuevos} (esperado: 30)"
        )

        if productos_iniciales + productos_nuevos != total_productos:
            print(
                f"  [ALERTA] {productos_iniciales} + {productos_nuevos} = {productos_iniciales + productos_nuevos}"
            )
            print(f"           No coincide con total de {total_productos}")
        else:
            print(
                f"  [OK] {productos_iniciales} + {productos_nuevos} = {total_productos}"
            )

        print()

        # ============================================================
        # 2. VALIDAR ORDENES DE COMPRA Y FACTURAS
        # ============================================================
        print("2. VALIDACION DE ORDENES DE COMPRA / FACTURAS")
        print("-" * 80)

        ordenes = OrdenCompra.query.all()
        facturas = Factura.query.all()

        num_ordenes = len(ordenes)
        num_facturas = len(facturas)

        print(f"Total de ordenes de compra: {num_ordenes} (esperado: 9)")
        print(f"Total de facturas: {num_facturas} (esperado: 9)")

        # Calcular total de facturas
        total_facturas = 0.0
        for factura in facturas:
            total = float(factura.total or 0)
            total_facturas += total

        print(f"Total en valor de facturas: ${total_facturas:,.2f}")
        print(f"Esperado: $94,927.15")

        diferencia = abs(total_facturas - 94927.15)
        if diferencia < 0.01:
            print(f"  [OK] Coincide perfectamente")
        else:
            print(f"  [DIFERENCIA] ${diferencia:,.2f}")

        print()
        print("Detalles de Facturas:")
        print(f"{'Numero':<15} {'Estado':<15} {'Procesada':<12} {'Total':<15}")
        print("-" * 57)
        for factura in facturas:
            estado = factura.estado or "N/A"
            procesada = "Si" if factura.procesada_inventario else "No"
            print(
                f"{factura.numero_factura:<15} {estado:<15} {procesada:<12} ${float(factura.total or 0):<14,.2f}"
            )

        print()

        # ============================================================
        # 3. VALIDAR REQUISICIONES
        # ============================================================
        print("3. VALIDACION DE REQUISICIONES")
        print("-" * 80)

        requisiciones = Requisicion.query.all()
        num_requisiciones = len(requisiciones)

        print(f"Total de requisiciones: {num_requisiciones} (esperado: 77)")

        if num_requisiciones == 77:
            print(f"  [OK]")
        else:
            print(f"  [DIFERENCIA] {num_requisiciones - 77}")

        # Distribuir por estado
        from sqlalchemy import func

        estados = (
            db.session.query(Requisicion.estado, func.count(Requisicion.id))
            .group_by(Requisicion.estado)
            .all()
        )

        print()
        print("Requisiciones por estado:")
        for estado, count in estados:
            print(f"  {estado}: {count}")

        print()

        # ============================================================
        # 4. RESUMEN FINAL
        # ============================================================
        print("=" * 80)
        print("RESUMEN FINAL DE VALIDACION")
        print("=" * 80)
        print()

        validaciones = [
            (total_productos == 104, f"Productos: {total_productos}/104"),
            (
                productos_iniciales == 74,
                f"Productos iniciales: {productos_iniciales}/74",
            ),
            (productos_nuevos == 30, f"Productos nuevos: {productos_nuevos}/30"),
            (num_ordenes == 9, f"Ordenes de compra: {num_ordenes}/9"),
            (num_facturas == 9, f"Facturas: {num_facturas}/9"),
            (
                diferencia < 0.01,
                f"Total facturas: ${total_facturas:,.2f} (esperado: $94,927.15)",
            ),
            (num_requisiciones == 77, f"Requisiciones: {num_requisiciones}/77"),
        ]

        todos_ok = True
        for resultado, descripcion in validaciones:
            status = "[OK]" if resultado else "[ERROR]"
            print(f"{status} {descripcion}")
            if not resultado:
                todos_ok = False

        print()
        print("=" * 80)
        if todos_ok:
            print("TODOS LOS DATOS SON CORRECTOS - SISTEMA VALIDADO")
        else:
            print("HAY INCONSISTENCIAS - REVISAR ARRIBA")
        print("=" * 80)
        print()


if __name__ == "__main__":
    validar_datos()
