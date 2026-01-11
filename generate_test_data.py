#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para generar datos de prueba completos
"""

import sys
import io

# Configurar stdout para UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

import os
import sys
from datetime import datetime, timedelta
from decimal import Decimal
import random

os.chdir("C:\\Users\\francisco.castaneda\\almacen-pinfra")
sys.path.insert(0, ".")

from app import app
from src.models import db
from src.models.inventario import Producto, CategoriaProducto, UnidadMedida, Marca
from src.models.compras import (
    Proveedor,
    OrdenCompra,
    OrdenCompraDetalle,
    Factura,
    FacturaDetalle,
)
from src.models.requisiciones import Requisicion, RequisicionDetalle
from src.models.usuarios import Usuario, Rol

print("Generando datos de prueba...")

with app.app_context():
    try:
        # Limpiar datos existentes
        print("1. Limpiando BD...")
        db.session.query(RequisicionDetalle).delete()
        db.session.query(Requisicion).delete()
        db.session.query(FacturaDetalle).delete()
        db.session.query(Factura).delete()
        db.session.query(OrdenCompraDetalle).delete()
        db.session.query(OrdenCompra).delete()
        db.session.query(Producto).delete()
        db.session.query(UnidadMedida).delete()
        db.session.query(CategoriaProducto).delete()
        db.session.query(Marca).delete()
        db.session.query(Proveedor).delete()
        db.session.commit()
        print("   [OK] BD limpia")

        # Crear catálogos
        print("2. Creando catálogos...")

        unidades = [
            UnidadMedida(nombre="Unidad", abreviatura="UN"),
            UnidadMedida(nombre="Kilogramo", abreviatura="KG"),
            UnidadMedida(nombre="Litro", abreviatura="LT"),
            UnidadMedida(nombre="Metro", abreviatura="MT"),
        ]
        db.session.add_all(unidades)
        db.session.commit()

        categorias = [
            CategoriaProducto(
                nombre="Electrónica", descripcion="Componentes electrónicos"
            ),
            CategoriaProducto(
                nombre="Herramientas", descripcion="Herramientas y accesorios"
            ),
            CategoriaProducto(
                nombre="Material de Oficina",
                descripcion="Papelería y material de oficina",
            ),
            CategoriaProducto(nombre="Químicos", descripcion="Productos químicos"),
        ]
        db.session.add_all(categorias)
        db.session.commit()

        marcas = [
            Marca(nombre="Samsung", codigo="SAM"),
            Marca(nombre="LG", codigo="LG"),
            Marca(nombre="HP", codigo="HP"),
            Marca(nombre="Canon", codigo="CAN"),
        ]
        db.session.add_all(marcas)
        db.session.commit()

        print("   ✓ Catálogos creados")

        # Crear proveedores
        print("3. Creando proveedores...")

        proveedores = [
            Proveedor(
                codigo="PRV001",
                nombre="Tech Supplies Inc",
                contacto="Juan Pérez",
                email="info@techsupplies.com",
                telefono="555-1001",
                dias_entrega=5,
                activo=True,
            ),
            Proveedor(
                codigo="PRV002",
                nombre="Industrial Components Ltd",
                contacto="María García",
                email="sales@indcomp.com",
                telefono="555-1002",
                dias_entrega=7,
                activo=True,
            ),
            Proveedor(
                codigo="PRV003",
                nombre="Office World",
                contacto="Carlos López",
                email="support@officeworld.com",
                telefono="555-1003",
                dias_entrega=3,
                activo=True,
            ),
        ]
        db.session.add_all(proveedores)
        db.session.commit()

        print("   ✓ Proveedores creados")

        # Crear productos
        print("4. Creando productos...")

        productos_data = [
            (
                "SKU001",
                'Monitor LED 24"',
                categorias[0],
                marcas[0],
                unidades[0],
                100.00,
            ),
            (
                "SKU002",
                "Teclado Mecánico",
                categorias[0],
                marcas[1],
                unidades[0],
                50.00,
            ),
            (
                "SKU003",
                "Mouse Inalámbrico",
                categorias[0],
                marcas[2],
                unidades[0],
                20.00,
            ),
            (
                "SKU004",
                "Escritorio Madera",
                categorias[1],
                marcas[3],
                unidades[0],
                150.00,
            ),
            (
                "SKU005",
                "Silla Ejecutiva",
                categorias[1],
                marcas[3],
                unidades[0],
                200.00,
            ),
            ("SKU006", "Papel Bond A4", categorias[2], None, unidades[0], 3.00),
            ("SKU007", "Tinta Impresora", categorias[2], None, unidades[0], 15.00),
            ("SKU008", "Alcohol Industrial", categorias[3], None, unidades[1], 25.00),
        ]

        productos = []
        for sku, nombre, categoria, marca, unidad, costo in productos_data:
            p = Producto(
                sku=sku,
                nombre=nombre,
                categoria_id=categoria.id,
                marca_id=marca.id if marca else None,
                unidad_medida_id=unidad.id,
                stock_actual=Decimal(random.randint(50, 500)),
                stock_minimo=Decimal(10),
                stock_maximo=Decimal(1000),
                costo_unitario=Decimal(str(costo)),
                costo_promedio=Decimal(str(costo)),
                activo=True,
            )
            productos.append(p)
            db.session.add(p)

        db.session.commit()
        print(f"   ✓ {len(productos)} productos creados")

        # Crear órdenes de compra
        print("5. Creando órdenes de compra...")

        ordenes = []
        for i in range(5):
            orden = OrdenCompra(
                numero=f"ORD-20260{100+i}",
                proveedor_id=random.choice(proveedores).id,
                fecha_creacion=datetime.now().date()
                - timedelta(days=random.randint(1, 30)),
                fecha_estimada_entrega=datetime.now().date()
                + timedelta(days=random.randint(3, 15)),
                estado="Completada",
                total=Decimal(str(random.randint(1000, 5000))),
            )
            ordenes.append(orden)
            db.session.add(orden)

        db.session.commit()
        print(f"   ✓ {len(ordenes)} órdenes creadas")

        # Crear detalles de orden
        print("6. Creando detalles de órdenes...")

        detalles_count = 0
        for orden in ordenes:
            for _ in range(random.randint(2, 4)):
                prod = random.choice(productos)
                detalle = OrdenCompraDetalle(
                    orden_compra_id=orden.id,
                    producto_id=prod.id,
                    cantidad=Decimal(str(random.randint(5, 50))),
                    costo_unitario=Decimal(str(random.uniform(10, 500))),
                )
                db.session.add(detalle)
                detalles_count += 1

        db.session.commit()
        print(f"   ✓ {detalles_count} detalles de orden creados")

        # Crear facturas
        print("7. Creando facturas...")

        facturas = []
        for i, orden in enumerate(ordenes):
            factura = Factura(
                numero_factura=f"FAC-20260{100+i}",
                numero_serie=f"SER-{i:03d}",
                proveedor_id=orden.proveedor_id,
                orden_compra_id=orden.id,
                fecha_factura=orden.fecha_creacion
                + timedelta(days=random.randint(1, 5)),
                fecha_recepcion=orden.fecha_creacion
                + timedelta(days=random.randint(6, 10)),
                total=Decimal(str(random.randint(1000, 5000))),
                estado="Completada",
                procesada_inventario=True,
            )
            facturas.append(factura)
            db.session.add(factura)

        db.session.commit()
        print(f"   ✓ {len(facturas)} facturas creadas")

        # Crear detalles de factura
        print("8. Creando detalles de facturas...")

        detalles_fact = 0
        for factura in facturas:
            orden = db.session.query(OrdenCompra).get(factura.orden_compra_id)
            detalles = (
                db.session.query(OrdenCompraDetalle)
                .filter_by(orden_compra_id=orden.id)
                .all()
            )
            for detalle_orden in detalles:
                detalle_fact = FacturaDetalle(
                    factura_id=factura.id,
                    producto_id=detalle_orden.producto_id,
                    cantidad=detalle_orden.cantidad,
                    precio_unitario=detalle_orden.costo_unitario,
                    monto=detalle_orden.cantidad * detalle_orden.costo_unitario,
                    estado="Completada",
                )
                db.session.add(detalle_fact)
                detalles_fact += 1

        db.session.commit()
        print(f"   ✓ {detalles_fact} detalles de factura creados")

        # Crear requisiciones
        print("9. Creando requisiciones...")

        # Obtener usuario solicitante
        admin = db.session.query(Usuario).filter_by(nombre="admin").first()
        if not admin:
            admin = db.session.query(Usuario).first()

        requisiciones = []
        for i in range(5):
            req = Requisicion(
                numero=f"REQ-20260{100+i}",
                solicitante_id=admin.id if admin else None,
                fecha_solicitud=datetime.now() - timedelta(days=random.randint(1, 20)),
                estado="Entregada",
                tipo_entrega="normal",
            )
            requisiciones.append(req)
            db.session.add(req)

        db.session.commit()
        print(f"   ✓ {len(requisiciones)} requisiciones creadas")

        # Crear detalles de requisición
        print("10. Creando detalles de requisiciones...")

        detalles_req = 0
        for req in requisiciones:
            for _ in range(random.randint(1, 3)):
                prod = random.choice(productos)
                detalle = RequisicionDetalle(
                    requisicion_id=req.id,
                    producto_id=prod.id,
                    cantidad_solicitada=Decimal(str(random.randint(1, 20))),
                    cantidad_entregada=Decimal(str(random.randint(1, 20))),
                )
                db.session.add(detalle)
                detalles_req += 1

        db.session.commit()
        print(f"   ✓ {detalles_req} detalles de requisición creados")

        # Resumen final
        print("\n" + "=" * 60)
        print("RESUMEN DE DATOS GENERADOS:")
        print("=" * 60)
        print(f"✓ Productos: {len(productos)}")
        print(f"✓ Proveedores: {len(proveedores)}")
        print(f"✓ Órdenes de Compra: {len(ordenes)}")
        print(f"✓ Facturas: {len(facturas)}")
        print(f"✓ Requisiciones: {len(requisiciones)}")
        print("=" * 60)
        print("\n✓ Datos de prueba generados exitosamente!")

    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        import traceback

        traceback.print_exc()
        db.session.rollback()
        sys.exit(1)
