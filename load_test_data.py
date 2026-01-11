#!/usr/bin/env python
"""
Script para cargar datos de prueba en la base de datos
Crea productos, proveedores y demás datos de prueba para desarrollo
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app import create_app
from src.models import (
    db,
    Producto,
    CategoriaProducto,
    UnidadMedida,
    Proveedor,
)


def load_test_data():
    """Cargar datos de prueba en la BD"""

    app = create_app()

    with app.app_context():
        print("\n[*] Cargando datos de prueba...")

        # Obtener categorías y unidades existentes
        cat_limpieza = CategoriaProducto.query.filter_by(nombre="Limpieza").first()
        cat_mantenimiento = CategoriaProducto.query.filter_by(
            nombre="Mantenimiento"
        ).first()
        cat_oficina = CategoriaProducto.query.filter_by(nombre="Oficina").first()
        cat_seguridad = CategoriaProducto.query.filter_by(nombre="Seguridad").first()
        cat_herramientas = CategoriaProducto.query.filter_by(
            nombre="Herramientas"
        ).first()

        und_litro = UnidadMedida.query.filter_by(codigo="Lt").first()
        und_pieza = UnidadMedida.query.filter_by(codigo="Pza").first()
        und_kg = UnidadMedida.query.filter_by(codigo="Kg").first()
        und_ml = UnidadMedida.query.filter_by(codigo="ml").first()
        und_caja = UnidadMedida.query.filter_by(codigo="Cj").first()

        # Datos de productos de prueba
        productos_data = [
            # Categoría: Limpieza
            {
                "sku": "LIM-001",
                "nombre": "Detergente Multiusos",
                "descripcion": "Detergente multiusos para pisos y superficies",
                "categoria": cat_limpieza,
                "unidad": und_litro,
                "precio": 45.50,
                "stock": 50,
            },
            {
                "sku": "LIM-002",
                "nombre": "Cloro Desinfectante",
                "descripcion": "Cloro desinfectante concentrado",
                "categoria": cat_limpieza,
                "unidad": und_litro,
                "precio": 38.00,
                "stock": 35,
            },
            {
                "sku": "LIM-003",
                "nombre": "Jabón Líquido",
                "descripcion": "Jabón líquido para manos",
                "categoria": cat_limpieza,
                "unidad": und_litro,
                "precio": 32.50,
                "stock": 60,
            },
            {
                "sku": "LIM-004",
                "nombre": "Papel Higiénico",
                "descripcion": "Rollo de papel higiénico de 100 metros",
                "categoria": cat_limpieza,
                "unidad": und_pieza,
                "precio": 5.50,
                "stock": 200,
            },
            {
                "sku": "LIM-005",
                "nombre": "Toallas de Papel",
                "descripcion": "Toallas de papel para secado",
                "categoria": cat_limpieza,
                "unidad": und_pieza,
                "precio": 12.00,
                "stock": 150,
            },
            # Categoría: Mantenimiento
            {
                "sku": "MAN-001",
                "nombre": "Aceite Lubricante",
                "descripcion": "Aceite lubricante industrial premium",
                "categoria": cat_mantenimiento,
                "unidad": und_litro,
                "precio": 125.00,
                "stock": 25,
            },
            {
                "sku": "MAN-002",
                "nombre": "Grasa Sintética",
                "descripcion": "Grasa sintética de alta performance",
                "categoria": cat_mantenimiento,
                "unidad": und_kg,
                "precio": 95.50,
                "stock": 15,
            },
            {
                "sku": "MAN-003",
                "nombre": "WD-40 Desbloquejador",
                "descripcion": "Spray desbloquejador y lubricante",
                "categoria": cat_mantenimiento,
                "unidad": und_pieza,
                "precio": 65.00,
                "stock": 40,
            },
            {
                "sku": "MAN-004",
                "nombre": "Correa de Transmisión",
                "descripcion": "Correa de goma para máquinas",
                "categoria": cat_mantenimiento,
                "unidad": und_pieza,
                "precio": 85.00,
                "stock": 12,
            },
            # Categoría: Oficina
            {
                "sku": "OFI-001",
                "nombre": "Papel A4 500 hojas",
                "descripcion": "Resma de papel A4 para impresora",
                "categoria": cat_oficina,
                "unidad": und_pieza,
                "precio": 55.00,
                "stock": 100,
            },
            {
                "sku": "OFI-002",
                "nombre": "Bolígrafos Azul (caja x12)",
                "descripcion": "Caja de 12 bolígrafos azul",
                "categoria": cat_oficina,
                "unidad": und_pieza,
                "precio": 18.50,
                "stock": 80,
            },
            {
                "sku": "OFI-003",
                "nombre": "Libretas Rayadas",
                "descripcion": "Libreta tamaño A5 rayada",
                "categoria": cat_oficina,
                "unidad": und_pieza,
                "precio": 22.00,
                "stock": 60,
            },
            {
                "sku": "OFI-004",
                "nombre": "Cinta Adhesiva 48mm",
                "descripcion": "Rollo de cinta adhesiva ancho estándar",
                "categoria": cat_oficina,
                "unidad": und_pieza,
                "precio": 8.50,
                "stock": 120,
            },
            # Categoría: Seguridad
            {
                "sku": "SEG-001",
                "nombre": "Casco de Seguridad",
                "descripcion": "Casco de seguridad tipo industrial",
                "categoria": cat_seguridad,
                "unidad": und_pieza,
                "precio": 145.00,
                "stock": 20,
            },
            {
                "sku": "SEG-002",
                "nombre": "Guantes de Nitrilo",
                "descripcion": "Caja de 100 guantes nitrilo talla M",
                "categoria": cat_seguridad,
                "unidad": und_pieza,
                "precio": 35.50,
                "stock": 50,
            },
            {
                "sku": "SEG-003",
                "nombre": "Chaleco Reflectante",
                "descripcion": "Chaleco de seguridad reflectante",
                "categoria": cat_seguridad,
                "unidad": und_pieza,
                "precio": 55.00,
                "stock": 30,
            },
            {
                "sku": "SEG-004",
                "nombre": "Botines de Seguridad",
                "descripcion": "Botines con puntera de acero",
                "categoria": cat_seguridad,
                "unidad": und_pieza,
                "precio": 185.00,
                "stock": 15,
            },
            # Categoría: Herramientas
            {
                "sku": "HER-001",
                "nombre": "Martillo Garra 500g",
                "descripcion": "Martillo con cabeza de acero",
                "categoria": cat_herramientas,
                "unidad": und_pieza,
                "precio": 75.00,
                "stock": 25,
            },
            {
                "sku": "HER-002",
                "nombre": "Destornillador Phillips",
                "descripcion": "Destornillador tipo Phillips",
                "categoria": cat_herramientas,
                "unidad": und_pieza,
                "precio": 22.50,
                "stock": 60,
            },
            {
                "sku": "HER-003",
                "nombre": "Llave Inglesa Ajustable",
                "descripcion": "Llave inglesa de 300mm",
                "categoria": cat_herramientas,
                "unidad": und_pieza,
                "precio": 95.00,
                "stock": 18,
            },
            {
                "sku": "HER-004",
                "nombre": "Cinta Métrica 5m",
                "descripcion": "Cinta métrica retráctil de 5 metros",
                "categoria": cat_herramientas,
                "unidad": und_pieza,
                "precio": 32.00,
                "stock": 40,
            },
        ]

        print("  [-] Creando productos...")
        productos_creados = 0
        for prod_data in productos_data:
            if not Producto.query.filter_by(sku=prod_data["sku"]).first():
                producto = Producto(
                    sku=prod_data["sku"],
                    nombre=prod_data["nombre"],
                    descripcion=prod_data["descripcion"],
                    categoria_id=prod_data["categoria"].id,
                    unidad_medida_id=prod_data["unidad"].id,
                    stock_actual=prod_data["stock"],
                    stock_minimo=5,
                    stock_maximo=200,
                    costo_unitario=prod_data["precio"],
                    activo=True,
                )
                db.session.add(producto)
                productos_creados += 1

        db.session.commit()
        print(f"     [OK] {productos_creados} productos creados")

        # Crear proveedores de prueba si no existen
        print("  [-] Creando proveedores...")
        proveedores_data = [
            {
                "codigo": "PROV-001",
                "nombre": "Proveedora Distributora S.A.",
                "contacto": "Juan Pérez",
                "telefono": "555-1234",
                "email": "contacto@dist.com",
            },
            {
                "codigo": "PROV-002",
                "nombre": "Importadora General Ltda.",
                "contacto": "María García",
                "telefono": "555-5678",
                "email": "ventas@importadora.com",
            },
            {
                "codigo": "PROV-003",
                "nombre": "Fabricante Local SA",
                "contacto": "Carlos López",
                "telefono": "555-9012",
                "email": "pedidos@fablocal.com",
            },
        ]

        proveedores_creados = 0
        for prov_data in proveedores_data:
            if not Proveedor.query.filter_by(codigo=prov_data["codigo"]).first():
                proveedor = Proveedor(
                    codigo=prov_data["codigo"],
                    nombre=prov_data["nombre"],
                    contacto=prov_data["contacto"],
                    telefono=prov_data["telefono"],
                    email=prov_data["email"],
                    dias_entrega=3,
                    activo=True,
                )
                db.session.add(proveedor)
                proveedores_creados += 1

        db.session.commit()
        print(f"     [OK] {proveedores_creados} proveedores creados")

        # Crear registros de inventario
        print("  [-] Inicializando registros de inventario...")
        try:
            from src.models import Inventario

            inventario_creado = 0
            for producto in Producto.query.all():
                if not Inventario.query.filter_by(producto_id=producto.id).first():
                    inventario = Inventario(
                        producto_id=producto.id,
                        cantidad=producto.stock_actual,
                        cantidad_disponible=producto.stock_actual,
                        cantidad_reservada=0,
                        ubicacion="ALMACEN-01",
                    )
                    db.session.add(inventario)
                    inventario_creado += 1

            db.session.commit()
            if inventario_creado > 0:
                print(f"     [OK] {inventario_creado} registros de inventario creados")
            else:
                print("     [OK] Registros de inventario ya existían")
        except Exception as e:
            print(f"     ⚠ Error al crear inventario: {e}")

        # Mostrar resumen
        print("\n" + "=" * 60)
        print("[SUCCESS] DATOS DE PRUEBA CARGADOS EXITOSAMENTE")
        print("=" * 60)
        print(f"Total Productos: {Producto.query.count()}")
        print(f"Total Proveedores: {Proveedor.query.count()}")
        try:
            print(f"Total en Inventario: {Inventario.query.count()}")
        except:
            pass
        print("=" * 60 + "\n")


if __name__ == "__main__":
    load_test_data()
