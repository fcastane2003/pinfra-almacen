#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para cargar datos de prueba completos en el sistema
Carga: Productos, Proveedores, Órdenes de Compra, Requisiciones
"""

import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from app import create_app
from src.models.compras import Proveedor, OrdenCompra, OrdenCompraDetalle
from src.models.inventario import Producto
from src.models import db
from datetime import datetime, timedelta
import random

app = create_app()


def crear_datos_prueba():
    """Crear datos de prueba completos"""
    with app.app_context():
        print("\n" + "=" * 80)
        print("CARGANDO DATOS DE PRUEBA")
        print("=" * 80 + "\n")

        # 1. Crear Proveedores
        print("[*] Creando proveedores...")
        proveedores_data = [
            {
                "nombre": "Supplier A",
                "contacto": "Juan Perez",
                "email": "juan@supplier-a.com",
                "telefono": "3101234567",
            },
            {
                "nombre": "Supplier B",
                "contacto": "Maria Garcia",
                "email": "maria@supplier-b.com",
                "telefono": "3107654321",
            },
            {
                "nombre": "Supplier C",
                "contacto": "Carlos Lopez",
                "email": "carlos@supplier-c.com",
                "telefono": "3102345678",
            },
        ]

        proveedores = []
        for prov_data in proveedores_data:
            prov = Proveedor.query.filter_by(nombre=prov_data["nombre"]).first()
            if not prov:
                prov = Proveedor(
                    codigo=f"PROV-{str(len(proveedores)+1).zfill(3)}",
                    nombre=prov_data["nombre"],
                    contacto=prov_data["contacto"],
                    email=prov_data["email"],
                    telefono=prov_data["telefono"],
                    activo=True,
                    dias_entrega=5,
                    terminos_pago="30 días",
                )
                db.session.add(prov)
                db.session.flush()
            proveedores.append(prov)
        db.session.commit()
        print(f"[OK] {len(proveedores)} proveedores creados/verificados")

        # 2. Crear Productos
        print("[*] Creando productos...")
        productos_data = [
            {
                "nombre": "Laptop Dell",
                "sku": "PROD-001",
                "cantidad": 50,
                "precio": 800,
            },
            {
                "nombre": 'Monitor LG 24"',
                "sku": "PROD-002",
                "cantidad": 100,
                "precio": 250,
            },
            {
                "nombre": "Keyboard Mecánico",
                "sku": "PROD-003",
                "cantidad": 200,
                "precio": 120,
            },
            {
                "nombre": "Mouse Inalámbrico",
                "sku": "PROD-004",
                "cantidad": 300,
                "precio": 45,
            },
            {
                "nombre": "Cable USB-C",
                "sku": "PROD-005",
                "cantidad": 500,
                "precio": 15,
            },
            {
                "nombre": "Adaptador HDMI",
                "sku": "PROD-006",
                "cantidad": 250,
                "precio": 25,
            },
            {
                "nombre": "Hub USB 4 puertos",
                "sku": "PROD-007",
                "cantidad": 150,
                "precio": 35,
            },
            {
                "nombre": "Disco SSD 500GB",
                "sku": "PROD-008",
                "cantidad": 80,
                "precio": 60,
            },
            {
                "nombre": "Memoria RAM 8GB",
                "sku": "PROD-009",
                "cantidad": 120,
                "precio": 80,
            },
            {
                "nombre": "Fuente Power 650W",
                "sku": "PROD-010",
                "cantidad": 40,
                "precio": 120,
            },
        ]

        productos = []
        for prod_data in productos_data:
            prod = Producto.query.filter_by(sku=prod_data["sku"]).first()
            if not prod:
                prod = Producto(
                    sku=prod_data["sku"],
                    nombre=prod_data["nombre"],
                    descripcion=f"Descripción de {prod_data['nombre']}",
                    stock_actual=prod_data["cantidad"],
                    stock_minimo=10,
                    stock_maximo=1000,
                    costo_unitario=prod_data["precio"] * 0.7,
                    costo_promedio=prod_data["precio"] * 0.7,
                    activo=True,
                )
                db.session.add(prod)
                db.session.flush()
            productos.append(prod)
        db.session.commit()
        print(f"[OK] {len(productos)} productos creados/verificados")

        # 3. Crear Órdenes de Compra
        print("[*] Creando órdenes de compra...")
        ordenes_creadas = 0

        for i in range(5):
            orden = OrdenCompra(
                numero=f"OC-2026-{1001+i}",
                fecha_creacion=(
                    datetime.now() - timedelta(days=random.randint(1, 30))
                ).date(),
                proveedor_id=random.choice(proveedores).id,
                estado="Completada",
                total=0,
                observaciones=f"Orden de prueba #{i+1}",
            )
            db.session.add(orden)
            db.session.flush()

            # Agregar detalles de orden
            for j in range(random.randint(2, 4)):
                prod = random.choice(productos)
                cantidad = random.randint(5, 50)
                costo_unitario = float(prod.costo_unitario)
                subtotal = cantidad * costo_unitario

                detalle = OrdenCompraDetalle(
                    orden_compra_id=orden.id,
                    producto_id=prod.id,
                    cantidad=cantidad,
                    costo_unitario=costo_unitario,
                )
                db.session.add(detalle)
                orden.total += subtotal

            ordenes_creadas += 1

        db.session.commit()
        print(f"[OK] {ordenes_creadas} órdenes de compra creadas")

        print("\n" + "=" * 80)
        print("RESUMEN DE DATOS CARGADOS")
        print("=" * 80)
        print(f"  Proveedores: {len(proveedores)}")
        print(f"  Productos: {len(productos)}")
        print(f"  Órdenes de Compra: {ordenes_creadas}")
        print("=" * 80 + "\n")

        return {
            "success": True,
            "proveedores": len(proveedores),
            "productos": len(productos),
            "ordenes": ordenes_creadas,
        }


if __name__ == "__main__":
    try:
        resultado = crear_datos_prueba()
        print(f"\n[OK] DATOS DE PRUEBA CARGADOS EXITOSAMENTE\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] {str(e)}\n")
        import traceback

        traceback.print_exc()
        sys.exit(1)
