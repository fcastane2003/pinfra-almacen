#!/usr/bin/env python
"""
Script para generar datos de prueba completos
"""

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
            UnidadMedida(codigo="UN", nombre="Unidad"),
            UnidadMedida(codigo="KG", nombre="Kilogramo"),
            UnidadMedida(codigo="LT", nombre="Litro"),
            UnidadMedida(codigo="MT", nombre="Metro"),
        ]
        db.session.add_all(unidades)
        db.session.commit()

        categorias = [
            CategoriaProducto(
                nombre="Electronica", descripcion="Componentes electronicos"
            ),
            CategoriaProducto(
                nombre="Herramientas", descripcion="Herramientas y accesorios"
            ),
            CategoriaProducto(
                nombre="Material Oficina", descripcion="Papeleria y material de oficina"
            ),
            CategoriaProducto(nombre="Quimicos", descripcion="Productos quimicos"),
        ]
        db.session.add_all(categorias)
        db.session.commit()

        marcas = [
            Marca(nombre="Samsung"),
            Marca(nombre="LG"),
            Marca(nombre="HP"),
            Marca(nombre="Canon"),
        ]
        db.session.add_all(marcas)
        db.session.commit()

        print("   [OK] Catalogos creados")

        # Crear proveedores
        print("3. Creando proveedores...")

        proveedores = [
            Proveedor(
                codigo="PRV001",
                nombre="Tech Supplies Inc",
                contacto="Juan Perez",
                email="info@techsupplies.com",
                telefono="555-1001",
                dias_entrega=5,
                activo=True,
            ),
            Proveedor(
                codigo="PRV002",
                nombre="Industrial Components Ltd",
                contacto="Maria Garcia",
                email="sales@indcomp.com",
                telefono="555-1002",
                dias_entrega=7,
                activo=True,
            ),
            Proveedor(
                codigo="PRV003",
                nombre="Office World",
                contacto="Carlos Lopez",
                email="support@officeworld.com",
                telefono="555-1003",
                dias_entrega=3,
                activo=True,
            ),
        ]
        db.session.add_all(proveedores)
        db.session.commit()

        print("   [OK] Proveedores creados")

        # Crear productos
        print("4. Creando productos...")

        productos_data = [
            ("SKU001", "Monitor LED 24", categorias[0], marcas[0], unidades[0], 100.00),
            (
                "SKU002",
                "Teclado Mecanico",
                categorias[0],
                marcas[1],
                unidades[0],
                50.00,
            ),
            (
                "SKU003",
                "Mouse Inalambrico",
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
        print("   [OK] {} productos creados".format(len(productos)))

        # Crear órdenes de compra
        print("5. Creando ordenes de compra...")

        ordenes = []
        for i in range(5):
            orden = OrdenCompra(
                numero="ORD-20260{}".format(100 + i),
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
        print("   [OK] {} ordenes creadas".format(len(ordenes)))

        # Crear detalles de orden
        print("6. Creando detalles de ordenes...")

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
        print("   [OK] {} detalles de orden creados".format(detalles_count))

        # Crear facturas
        print("7. Creando facturas...")

        facturas = []
        for i, orden in enumerate(ordenes):
            factura = Factura(
                numero_factura="FAC-20260{}".format(100 + i),
                numero_serie="SER-{:03d}".format(i),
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
        print("   [OK] {} facturas creadas".format(len(facturas)))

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
        print("   [OK] {} detalles de factura creados".format(detalles_fact))

        # Crear requisiciones
        print("9. Creando requisiciones...")

        # Obtener o crear usuario solicitante
        solicitante = db.session.query(Usuario).first()

        if not solicitante:
            # Crear usuario de prueba
            import bcrypt

            solicitante = Usuario(
                codigo="USR999",
                nombre="Sistema",
                username="sistema",
                email="sistema@pinfra.com",
                activo=True,
            )
            solicitante.set_password("password")
            db.session.add(solicitante)
            db.session.commit()

        requisiciones = []
        for i in range(5):
            req = Requisicion(
                numero="REQ-20260{}".format(100 + i),
                solicitante_id=solicitante.id,
                fecha_solicitud=datetime.now() - timedelta(days=random.randint(1, 20)),
                estado="Entregada",
                tipo_entrega="normal",
            )
            requisiciones.append(req)
            db.session.add(req)

        db.session.commit()
        print("   [OK] {} requisiciones creadas".format(len(requisiciones)))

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
        print("   [OK] {} detalles de requisicion creados".format(detalles_req))

        # Resumen final
        print("\n" + "=" * 60)
        print("RESUMEN DE DATOS GENERADOS:")
        print("=" * 60)
        print("[OK] Productos: {}".format(len(productos)))
        print("[OK] Proveedores: {}".format(len(proveedores)))
        print("[OK] Ordenes de Compra: {}".format(len(ordenes)))
        print("[OK] Facturas: {}".format(len(facturas)))
        print("[OK] Requisiciones: {}".format(len(requisiciones)))
        print("=" * 60)
        print("\n[OK] Datos de prueba generados exitosamente!")

    except Exception as e:
        print("\n[ERROR] Error: {}".format(str(e)))
        import traceback

        traceback.print_exc()
        db.session.rollback()
        sys.exit(1)
