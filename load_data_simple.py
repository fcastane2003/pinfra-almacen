#!/usr/bin/env python
"""Script para cargar datos de prueba realistas en la base de datos"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app import create_app
from src.models import (
    db,
    Producto,
    Proveedor,
    Marca,
    CategoriaProducto,
    UnidadMedida,
    Requisicion,
    RequisicionDetalle,
    MovimientoInventario,
)
from datetime import datetime, timedelta
import random


def load_sample_data():
    """Cargar datos de prueba"""

    app = create_app()

    with app.app_context():
        print("\n[*] Cargando datos de prueba realistas...")

        # 1. Crear marcas
        print("  [-] Creando marcas...")
        marcas_names = [
            "Kimberly-Clark",
            "Henkel",
            "SC Johnson",
            "Bosch",
            "Stanley",
            "3M",
            "Shell",
            "Xerox",
            "Bic",
            "Lombard",
        ]

        marcas = {}
        for nombre in marcas_names:
            if not Marca.query.filter_by(nombre=nombre).first():
                marca = Marca(nombre=nombre)
                db.session.add(marca)
                db.session.flush()
            marcas[nombre] = Marca.query.filter_by(nombre=nombre).first()
        db.session.commit()
        print(f"    [OK] {Marca.query.count()} marcas cargadas")

        # 2. Crear proveedores
        print("  [-] Creando proveedores...")
        proveedores_data = [
            {
                "codigo": "PROV-001",
                "nombre": "Distribuidora Nacional S.A.",
                "contacto": "Juan García",
                "email": "contacto@distribuidor.cl",
                "telefono": "+56 2 2345 6789",
                "dias_entrega": 3,
            },
            {
                "codigo": "PROV-002",
                "nombre": "Importadora Comercial Ltda.",
                "contacto": "María López",
                "email": "ventas@importadora.cl",
                "telefono": "+56 32 123 4567",
                "dias_entrega": 5,
            },
            {
                "codigo": "PROV-003",
                "nombre": "Equipos Industriales S.A.",
                "contacto": "Carlos Rodríguez",
                "email": "info@equiposindustriales.cl",
                "telefono": "+56 41 234 5678",
                "dias_entrega": 7,
            },
            {
                "codigo": "PROV-004",
                "nombre": "Suministros de Mantenimiento",
                "contacto": "Roberto Muñoz",
                "email": "pedidos@suministros.cl",
                "telefono": "+56 2 8765 4321",
                "dias_entrega": 2,
            },
            {
                "codigo": "PROV-005",
                "nombre": "Soluciones de Limpieza Express",
                "contacto": "Patricia Silva",
                "email": "ventas@soluciones-limpieza.cl",
                "telefono": "+56 2 9876 5432",
                "dias_entrega": 1,
            },
        ]

        for prov_data in proveedores_data:
            if not Proveedor.query.filter_by(codigo=prov_data["codigo"]).first():
                prov = Proveedor(**prov_data)
                db.session.add(prov)
        db.session.commit()
        print(f"    [OK] {Proveedor.query.count()} proveedores cargados")

        # 3. Crear productos
        print("  [-] Creando productos...")

        productos_data = [
            # Limpieza
            {
                "sku": "LIMP-001",
                "nombre": "Desinfectante Multipropósito 1L",
                "categoria": "Limpieza",
                "marca": "SC Johnson",
                "unidad": "Lt",
                "stock": 150,
                "precio": 3.50,
            },
            {
                "sku": "LIMP-002",
                "nombre": "Detergente Líquido Concentrado 5L",
                "categoria": "Limpieza",
                "marca": "Henkel",
                "unidad": "Lt",
                "stock": 80,
                "precio": 8.90,
            },
            {
                "sku": "LIMP-003",
                "nombre": "Papel Higiénico Rollo (500 hojas)",
                "categoria": "Limpieza",
                "marca": "Kimberly-Clark",
                "unidad": "Pza",
                "stock": 300,
                "precio": 1.20,
            },
            {
                "sku": "LIMP-004",
                "nombre": "Servilletas de Papel Paquete",
                "categoria": "Limpieza",
                "marca": "Kimberly-Clark",
                "unidad": "Pza",
                "stock": 200,
                "precio": 2.00,
            },
            {
                "sku": "LIMP-005",
                "nombre": "Bolsas de Basura 90L (50 unidades)",
                "categoria": "Limpieza",
                "marca": "SC Johnson",
                "unidad": "Cj",
                "stock": 45,
                "precio": 15.00,
            },
            # Mantenimiento
            {
                "sku": "MANT-001",
                "nombre": "Aceite Lubricante Máquinas 1L",
                "categoria": "Mantenimiento",
                "marca": "Shell",
                "unidad": "Lt",
                "stock": 60,
                "precio": 12.50,
            },
            {
                "sku": "MANT-002",
                "nombre": "Grasa Industrial 400g",
                "categoria": "Mantenimiento",
                "marca": "Bosch",
                "unidad": "Kg",
                "stock": 40,
                "precio": 8.75,
            },
            {
                "sku": "MANT-003",
                "nombre": "Filtro Aire Comprimido",
                "categoria": "Mantenimiento",
                "marca": "Bosch",
                "unidad": "Pza",
                "stock": 25,
                "precio": 22.00,
            },
            {
                "sku": "MANT-004",
                "nombre": "Correa de Transmisión V",
                "categoria": "Mantenimiento",
                "marca": "Stanley",
                "unidad": "Pza",
                "stock": 15,
                "precio": 35.50,
            },
            # Oficina
            {
                "sku": "OFIC-001",
                "nombre": "Papel Bond 80g A4 (resma 500 hojas)",
                "categoria": "Oficina",
                "marca": "Xerox",
                "unidad": "Pza",
                "stock": 120,
                "precio": 4.50,
            },
            {
                "sku": "OFIC-002",
                "nombre": "Boligrafos Azules (caja 50)",
                "categoria": "Oficina",
                "marca": "Bic",
                "unidad": "Cj",
                "stock": 30,
                "precio": 8.00,
            },
            {
                "sku": "OFIC-003",
                "nombre": "Cuadernos 100 hojas",
                "categoria": "Oficina",
                "marca": "Lombard",
                "unidad": "Pza",
                "stock": 75,
                "precio": 3.25,
            },
            # Seguridad
            {
                "sku": "SEG-001",
                "nombre": "Guantes de Latex Talla M (100 pares)",
                "categoria": "Seguridad",
                "marca": "3M",
                "unidad": "Cj",
                "stock": 50,
                "precio": 12.00,
            },
            {
                "sku": "SEG-002",
                "nombre": "Mascarillas KN95 (50 unidades)",
                "categoria": "Seguridad",
                "marca": "3M",
                "unidad": "Cj",
                "stock": 60,
                "precio": 20.00,
            },
            {
                "sku": "SEG-003",
                "nombre": "Lentes de Seguridad Policarbonato",
                "categoria": "Seguridad",
                "marca": "3M",
                "unidad": "Pza",
                "stock": 40,
                "precio": 15.50,
            },
            # Herramientas
            {
                "sku": "HERR-001",
                "nombre": "Destornillador Phillips Punta #2",
                "categoria": "Herramientas",
                "marca": "Stanley",
                "unidad": "Pza",
                "stock": 35,
                "precio": 5.75,
            },
            {
                "sku": "HERR-002",
                "nombre": "Llave Inglesa Ajustable 10 pulgadas",
                "categoria": "Herramientas",
                "marca": "Stanley",
                "unidad": "Pza",
                "stock": 20,
                "precio": 18.50,
            },
            {
                "sku": "HERR-003",
                "nombre": "Martillo 1 lb",
                "categoria": "Herramientas",
                "marca": "Stanley",
                "unidad": "Pza",
                "stock": 25,
                "precio": 12.00,
            },
        ]

        for prod_data in productos_data:
            if not Producto.query.filter_by(sku=prod_data["sku"]).first():
                categoria = CategoriaProducto.query.filter_by(
                    nombre=prod_data["categoria"]
                ).first()
                marca = marcas.get(prod_data["marca"])
                unidad = UnidadMedida.query.filter_by(
                    codigo=prod_data["unidad"]
                ).first()

                producto = Producto(
                    sku=prod_data["sku"],
                    nombre=prod_data["nombre"],
                    descripcion=f"Producto: {prod_data['nombre']}",
                    categoria_id=categoria.id if categoria else None,
                    marca_id=marca.id if marca else None,
                    unidad_medida_id=unidad.id if unidad else None,
                    stock_actual=prod_data["stock"],
                    stock_minimo=20,
                    stock_maximo=300,
                    costo_unitario=prod_data["precio"],
                    activo=True,
                )
                db.session.add(producto)
        db.session.commit()
        print(f"    [OK] {Producto.query.count()} productos cargados")

        # 4. Crear movimientos de inventario
        print("  [-] Creando movimientos de inventario...")
        for producto in Producto.query.all():
            if not MovimientoInventario.query.filter_by(
                producto_id=producto.id
            ).first():
                inv = MovimientoInventario(
                    producto_id=producto.id,
                    cantidad=producto.stock_actual,
                    tipo="ENTRADA",
                    observaciones="Stock inicial",
                    usuario_id=1,
                )
                db.session.add(inv)
        db.session.commit()
        print(f"    [OK] Movimientos de inventario creados")

        print("\n" + "=" * 80)
        print("[OK] DATOS DE PRUEBA CARGADOS EXITOSAMENTE")
        print("=" * 80)
        print(f"\nResumen de datos:")
        print(f"   - Marcas: {Marca.query.count()}")
        print(f"   - Proveedores: {Proveedor.query.count()}")
        print(f"   - Productos: {Producto.query.count()}")
        print(f"   - Movimientos de Inventario: {MovimientoInventario.query.count()}")
        print("\n¡Base de datos lista con datos de prueba!\n")

        return True


if __name__ == "__main__":
    try:
        load_sample_data()
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
