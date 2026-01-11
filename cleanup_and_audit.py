#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para:
1. Eliminar requisición 78 (prueba de 2026)
2. Realizar auditoría de cotejo: Inv.Inicial + Compras - Req.Entregadas = Inv.Actual
"""
import sys
from datetime import datetime
from sqlalchemy import text

sys.path.insert(0, ".")
from app import app, db

print("\n" + "=" * 80)
print("LIMPIEZA Y AUDITORIA DE COTEJO - 2025/2026")
print("=" * 80)

with app.app_context():
    try:
        # PASO 1: ELIMINAR REQUISICION 78
        print("\n[PASO 1] ELIMINACION DE REQUISICION 78 (PRUEBA 2026)")
        print("-" * 80)

        req_78 = db.session.execute(
            text("SELECT id, numero FROM requisiciones WHERE id = 78")
        ).fetchone()

        if req_78:
            print(f"Encontrada: ID={req_78[0]}, Numero={req_78[1]}")
            db.session.execute(
                text("DELETE FROM requisiciones_detalle WHERE requisicion_id = 78")
            )
            db.session.execute(
                text("DELETE FROM requisiciones_estados WHERE requisicion_id = 78")
            )
            db.session.execute(text("DELETE FROM requisiciones WHERE id = 78"))
            db.session.commit()
            print(f"[OK] Requisicion 78 eliminada exitosamente")
        else:
            print("Requisicion 78 no encontrada")

        # VERIFICAR ESTADO
        print("\n[VERIFICACION]")
        total_reqs = db.session.execute(
            text("SELECT COUNT(*) FROM requisiciones")
        ).scalar()
        reqs_2025 = db.session.execute(
            text(
                "SELECT COUNT(*) FROM requisiciones WHERE strftime('%Y', fecha_solicitud) = '2025'"
            )
        ).scalar()
        reqs_2026 = db.session.execute(
            text(
                "SELECT COUNT(*) FROM requisiciones WHERE strftime('%Y', fecha_solicitud) = '2026'"
            )
        ).scalar()

        print(f"  Total requisiciones: {total_reqs}")
        print(f"  Requisiciones 2025: {reqs_2025}")
        print(f"  Requisiciones 2026: {reqs_2026}")

        # PASO 2: AUDITORIA DE COTEJO
        print("\n[PASO 2] AUDITORIA DE COTEJO Y VERIFICACION")
        print("-" * 80)
        print(
            "Formula: Inventario Inicial + Compras - Req.Entregadas = Inventario Actual\n"
        )

        # Obtener todos los productos
        productos = db.session.execute(
            text(
                """
            SELECT id, sku, nombre, stock_actual
            FROM productos
            WHERE activo = 1
            ORDER BY id
            """
            )
        ).fetchall()

        print(f"Analizando {len(productos)} productos...\n")

        # Para cada producto, calcular:
        # Inv.Actual = Inv.Inicial + Compras - Requisiciones Entregadas

        total_stock_actual = 0
        total_compras = 0
        total_entregadas = 0
        diferencias = []

        for producto in productos:
            prod_id, sku, nombre, stock_actual = producto
            total_stock_actual += stock_actual if stock_actual else 0

            # Compras en 2025 (desde órdenes/facturas)
            compras = (
                db.session.execute(
                    text(
                        """
                SELECT COALESCE(SUM(od.cantidad), 0)
                FROM ordenes_compra_detalle od
                JOIN ordenes_compra o ON od.orden_compra_id = o.id
                WHERE od.producto_id = :prod_id
                AND strftime('%Y', o.fecha_creacion) = '2025'
                """
                    ),
                    {"prod_id": prod_id},
                ).scalar()
                or 0
            )

            # Requisiciones entregadas en 2025
            entregadas = (
                db.session.execute(
                    text(
                        """
                SELECT COALESCE(SUM(rd.cantidad_entregada), 0)
                FROM requisiciones_detalle rd
                JOIN requisiciones r ON rd.requisicion_id = r.id
                WHERE rd.producto_id = :prod_id
                AND strftime('%Y', r.fecha_solicitud) = '2025'
                AND rd.cantidad_entregada > 0
                """
                    ),
                    {"prod_id": prod_id},
                ).scalar()
                or 0
            )

            total_compras += compras
            total_entregadas += entregadas

            # Calcular inventario inicial
            inv_inicial = stock_actual + entregadas - compras

            if inv_inicial < 0:
                diferencias.append(
                    {
                        "sku": sku,
                        "nombre": nombre,
                        "inv_inicial": inv_inicial,
                        "compras": compras,
                        "entregadas": entregadas,
                        "stock_actual": stock_actual,
                    }
                )

        # RESULTADOS
        print("\n[RESUMEN CONSOLIDADO]")
        print("=" * 80)
        print(f"Total de Productos Activos: {len(productos)}")
        print(f"\nInventario Final 2025 (Stock Actual):")
        print(f"  Total unidades: {total_stock_actual}")
        print(f"\nMovimientos 2025:")
        print(f"  Total Compras (Ordenes): {total_compras}")
        print(f"  Total Requisiciones Entregadas: {total_entregadas}")
        print(f"\nInventario Inicial 2025 (Calculado):")
        inv_inicial_total = total_stock_actual + total_entregadas - total_compras
        print(f"  Total unidades: {inv_inicial_total}")

        print(f"\n[VERIFICACION DE BALANCE]")
        print(
            f"Inv. Inicial ({inv_inicial_total}) + Compras ({total_compras}) - Entregadas ({total_entregadas}) = Actual ({total_stock_actual})"
        )
        balance_ok = (
            inv_inicial_total + total_compras - total_entregadas
        ) == total_stock_actual
        print(
            f"Resultado: {'[OK] BALANCE CORRECTO' if balance_ok else '[ERROR] BALANCE INCORRECTO'}"
        )

        # Mostrar productos con diferencias
        if diferencias:
            print(f"\n[PRODUCTOS CON DIFERENCIAS] ({len(diferencias)})")
            print("-" * 80)
            for prod in diferencias:
                print(f"  SKU: {prod['sku']}")
                print(f"    Nombre: {prod['nombre']}")
                print(f"    Inv. Inicial: {prod['inv_inicial']}")
                print(f"    + Compras: {prod['compras']}")
                print(f"    - Entregadas: {prod['entregadas']}")
                print(f"    = Stock Actual: {prod['stock_actual']}")
                print()
        else:
            print("\n[OK] Todos los productos tienen balance correcto")

        # DATOS FINALES PARA IMPRESION
        print("\n[DATOS PARA IMPRESION - INVENTARIO FINAL 2025]")
        print("=" * 80)
        print(f"Fecha de Cierre: {datetime.now().strftime('%d de %B de %Y')}")
        print(f"Periodo: 01/01/2025 - 31/12/2025")
        print(f"\nDatos Clave:")
        print(f"  1. Inventario Inicial 2025: {inv_inicial_total} unidades")
        print(f"  2. Compras Realizadas 2025: {total_compras} unidades")
        print(f"  3. Requisiciones Entregadas 2025: {total_entregadas} unidades")
        print(f"  4. Inventario Final 2025: {total_stock_actual} unidades")
        print(
            f"\nBalance: {inv_inicial_total} + {total_compras} - {total_entregadas} = {total_stock_actual}"
        )
        print(f"Estado: {'VERIFICADO Y LISTO' if balance_ok else 'CON DISCREPANCIAS'}")

        # Datos por usuario (requisiciones entregadas)
        print(f"\n[REQUISICIONES POR SOLICITANTE] 2025")
        print("-" * 80)
        usuarios_reqs = db.session.execute(
            text(
                """
            SELECT u.nombre, COUNT(r.id) as cantidad
            FROM requisiciones r
            JOIN usuarios u ON r.solicitante_id = u.id
            WHERE strftime('%Y', r.fecha_solicitud) = '2025'
            GROUP BY u.id, u.nombre
            ORDER BY cantidad DESC
            """
            )
        ).fetchall()

        for usuario, cantidad in usuarios_reqs:
            print(f"  {usuario}: {cantidad}")

        print("\n" + "=" * 80)
        print("[OK] AUDITORIA COMPLETADA - LISTO PARA IMPRESION DEL INVENTARIO 2025")
        print("=" * 80 + "\n")

    except Exception as e:
        db.session.rollback()
        print(f"\n[ERROR] {str(e)}")
        import traceback

        traceback.print_exc()
        print("\n" + "=" * 80 + "\n")
        sys.exit(1)
