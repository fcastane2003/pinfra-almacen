#!/usr/bin/env python
"""
Script para cargar datos de prueba realistas en la base de datos
Ejecutar después de init_db.py
"""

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
    Usuario,
    Rol,
    Area,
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
        print("\n[*] Cargando datos de prueba...")

        # 1. Crear marcas
        print("  [-] Creando marcas...")
        marcas_data = [
            {"nombre": "Kimberly-Clark"},
            {"nombre": "Henkel"},
            {"nombre": "SC Johnson"},
            {"nombre": "Bosch"},
            {"nombre": "Stanley"},
            {"nombre": "3M"},
            {"nombre": "Shell"},
            {"nombre": "Xerox"},
            {"nombre": "Bic"},
            {"nombre": "Lombard"},
        ]

        marcas = {}
        for marca_data in marcas_data:
            if not Marca.query.filter_by(nombre=marca_data["nombre"]).first():
                marca = Marca(**marca_data)
                db.session.add(marca)
                db.session.flush()
                marcas[marca_data["nombre"]] = marca
            else:
                marcas[marca_data["nombre"]] = Marca.query.filter_by(
                    nombre=marca_data["nombre"]
                ).first()
        db.session.commit()
        print(f"    [OK] {Marca.query.count()} marcas cargadas")

        # 2. Crear proveedores
        print("  [-] Creando proveedores...")
        proveedores_data = [
            {
                "codigo": "PROV-001",
                "nombre": "Distribuidora Nacional S.A.",
                "ciudad": "Santiago",
                "pais": "Chile",
                "email": "contacto@distribuidor.cl",
                "telefono": "+56 2 2345 6789",
            },
            {
                "codigo": "PROV-002",
                "nombre": "Importadora Comercial Ltda.",
                "ciudad": "Valparaíso",
                "pais": "Chile",
                "email": "ventas@importadora.cl",
                "telefono": "+56 32 123 4567",
            },
            {
                "codigo": "PROV-003",
                "nombre": "Equipos Industriales S.A.",
                "ciudad": "Concepción",
                "pais": "Chile",
                "email": "info@equiposindustriales.cl",
                "telefono": "+56 41 234 5678",
            },
            {
                "codigo": "PROV-004",
                "nombre": "Suministros de Mantenimiento Cia.",
                "ciudad": "Santiago",
                "pais": "Chile",
                "email": "pedidos@suministros.cl",
                "telefono": "+56 2 8765 4321",
            },
            {
                "codigo": "PROV-005",
                "nombre": "Soluciones de Limpieza Express",
                "ciudad": "Santiago",
                "pais": "Chile",
                "email": "ventas@soluciones-limpieza.cl",
                "telefono": "+56 2 9876 5432",
            },
        ]

        proveedores = {}
        for prov_data in proveedores_data:
            if not Proveedor.query.filter_by(codigo=prov_data["codigo"]).first():
                prov = Proveedor(**prov_data)
                db.session.add(prov)
                db.session.flush()
                proveedores[prov_data["codigo"]] = prov
            else:
                proveedores[prov_data["codigo"]] = Proveedor.query.filter_by(
                    codigo=prov_data["codigo"]
                ).first()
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
                "nombre": "Bolígrafos Azules (caja 50)",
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
                "nombre": "Guantes de Látex Talla M (100 pares)",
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
                marca = Marca.query.filter_by(nombre=prod_data["marca"]).first()
                unidad = UnidadMedida.query.filter_by(
                    codigo=prod_data["unidad"]
                ).first()

                producto = Producto(
                    sku=prod_data["sku"],
                    nombre=prod_data["nombre"],
                    descripcion=f"Producto: {prod_data['nombre']}",
                    categoria_id=categoria.id,
                    marca_id=marca.id if marca else None,
                    unidad_medida_id=unidad.id,
                    stock_actual=prod_data["stock"],
                    stock_minimo=20,
                    stock_maximo=300,
                    precio_unitario=prod_data["precio"],
                    activo=True,
                )
                db.session.add(producto)
        db.session.commit()
        print(f"    [OK] {Producto.query.count()} productos cargados")

        # 4. Crear inventario inicial
        print("  [-] Creando registros de inventario...")
        for producto in Producto.query.all():
            if not MovimientoInventario.query.filter_by(
                producto_id=producto.id
            ).first():
                inv = MovimientoInventario(
                    producto_id=producto.id,
                    cantidad=producto.stock_actual,
                    tipo_movimiento="ENTRADA",
                    descripcion="Stock inicial",
                    usuario_id=1,
                )
                db.session.add(inv)
        db.session.commit()
        print(f"    [OK] Registros de inventario creados")

        # 5. Crear requisiciones de prueba
        print("  [-] Creando requisiciones de prueba...")
        try:
            admin = Usuario.query.filter_by(username="admin").first()
            areas = Area.query.all()

            for i in range(5):
                req = Requisicion(
                    numero=f"REQ-{2026}{str(1000 + i).zfill(5)}",
                    usuario_id=admin.id,
                    area_id=areas[i % len(areas)].id if areas else None,
                    descripcion=f"Requisición de prueba {i+1}",
                    estado="PENDIENTE" if i % 2 == 0 else "APROBADA",
                    fecha_creacion=datetime.now()
                    - timedelta(days=random.randint(1, 30)),
                )
                db.session.add(req)
                db.session.flush()

                # Agregar items a la requisición
                for j in range(random.randint(2, 5)):
                    producto = Producto.query.offset(
                        random.randint(0, Producto.query.count() - 1)
                    ).first()
                    if producto:
                        item = RequisicionDetalle(
                            requisicion_id=req.id,
                            producto_id=producto.id,
                            cantidad=random.randint(5, 50),
                            cantidad_aprobada=(
                                random.randint(5, 50)
                                if req.estado == "APROBADA"
                                else None
                            ),
                        )
                        db.session.add(item)

            db.session.commit()
            print(f"    [OK] Requisiciones creadas")
        except Exception as e:
            print(f"    [!] Error al crear requisiciones: {e}")
            db.session.rollback()

        print("\n" + "=" * 80)
        print("✅ DATOS DE PRUEBA CARGADOS EXITOSAMENTE")
        print("=" * 80)
        print(f"\n📊 RESUMEN DE DATOS:")
        print(f"   - Proveedores: {Proveedor.query.count()}")
        print(f"   - Productos: {Producto.query.count()}")
        print(f"   - Requisiciones: {Requisicion.query.count()}")
        print(f"   - Movimientos de Inventario: {MovimientoInventario.query.count()}")
        print("\n¡Base de datos lista con datos de prueba!\n")

        return True


if __name__ == "__main__":
    try:
        load_sample_data()
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
