#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para verificar qué datos hay en el sistema
"""

import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from app import create_app
from src.models import db

app = create_app()

with app.app_context():
    print("\n" + "=" * 80)
    print("INVENTARIO DE DATOS DEL SISTEMA")
    print("=" * 80 + "\n")

    # Datos principales
    tablas_datos = {
        "usuarios": "Usuarios del Sistema",
        "productos": "Productos en Inventario",
        "ordenes_compra": "Órdenes de Compra",
        "ordenes_compra_detalle": "Detalles de Órdenes",
        "requisiciones": "Requisiciones",
        "requisiciones_detalle": "Detalles Requisiciones",
        "proveedores": "Proveedores",
        "trazabilidad_lotes_fifo": "Lotes FIFO",
        "movimientos_inventario": "Movimientos de Inventario",
        "ubicaciones": "Ubicaciones de Almacén",
        "categorias_productos": "Categorías de Productos",
        "unidades_medida": "Unidades de Medida",
        "roles": "Roles del Sistema",
        "areas": "Áreas/Departamentos",
        "turnos": "Turnos de Trabajo",
    }

    totales = {}

    for tabla, descripcion in tablas_datos.items():
        try:
            query = f"SELECT COUNT(*) FROM {tabla}"
            count = db.session.execute(db.text(query)).scalar()
            totales[tabla] = count
            status = "✓" if count > 0 else "✗"
            print(f"  [{status}] {descripcion:35} {count:6} registros")
        except Exception as e:
            totales[tabla] = 0
            print(f"  [!] {descripcion:35} Error")

    print("\n" + "=" * 80)
    print("RESUMEN")
    print("=" * 80)

    total_registros = sum(totales.values())

    print(f"\n  Usuarios: {totales.get('usuarios', 0)}")
    print(f"  Productos: {totales.get('productos', 0)}")
    print(f"  Órdenes de Compra: {totales.get('ordenes_compra', 0)}")
    print(f"  Requisiciones: {totales.get('requisiciones', 0)}")
    print(f"  Lotes FIFO: {totales.get('trazabilidad_lotes_fifo', 0)}")
    print(f"  Proveedores: {totales.get('proveedores', 0)}")
    print(f"  Movimientos: {totales.get('movimientos_inventario', 0)}")
    print(f"  Ubicaciones: {totales.get('ubicaciones', 0)}")

    print(f"\n  TOTAL REGISTROS: {total_registros}")

    print("\n" + "=" * 80)
    if total_registros == 0:
        print("⚠️  EL SISTEMA ESTÁ VACÍO - SIN DATOS DE NEGOCIO")
        print("\nLos siguientes datos deben cargarse:")
        print("  • Productos")
        print("  • Proveedores")
        print("  • Órdenes de Compra")
        print("  • Requisiciones")
        print("  • Lotes de Trazabilidad FIFO")
        print("\nEjecutar: python generate_fifo_real_data.py")
    elif totales.get("productos", 0) == 0:
        print("⚠️  FALTA CARGAR DATOS DE PRODUCTO")
        print("Ejecutar: python generate_fifo_real_data.py")
    else:
        print(f"✓ El sistema tiene {total_registros} registros de datos")
    print("=" * 80 + "\n")
