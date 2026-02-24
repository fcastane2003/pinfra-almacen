#!/usr/bin/env python3
"""
Script para cargar datos de muestra en la base de datos
"""

import os
import sys
from app import app
from app import db
from src.models.inventario import (
    Marca,
    CategoriaProducto,
    UnidadMedida,
    Producto,
    Ubicacion,
    Lote,
)
from src.models.compras import Proveedor
from datetime import datetime, timedelta


def load_sample_data():
    """Cargar datos de muestra en la base de datos"""

    with app.app_context():
        print("\n" + "=" * 70)
        print("CARGANDO DATOS DE MUESTRA")
        print("=" * 70)

        # 1. Crear Marcas
        print("\n[*] Creando marcas...")
        marcas_data = [
            {"nombre": "Lysol", "pais_origen": "USA"},
            {"nombre": "CIF", "pais_origen": "Brasil"},
            {"nombre": "Fabuloso", "pais_origen": "Mexico"},
            {"nombre": "Ajax", "pais_origen": "USA"},
            {"nombre": "Desinfectol", "pais_origen": "Mexico"},
        ]

        marcas_dict = {}
        for marca_data in marcas_data:
            marca = Marca.query.filter_by(nombre=marca_data["nombre"]).first()
            if not marca:
                marca = Marca(
                    nombre=marca_data["nombre"], pais_origen=marca_data["pais_origen"]
                )
                db.session.add(marca)
                print(f"  ✓ Marca creada: {marca.nombre}")
            marcas_dict[marca_data["nombre"]] = marca

        db.session.commit()

        # 2. Crear Categorías (ya existen desde init_data)
        print("\n[*] Verificando categorías...")
        categorias_dict = {}
        for categoria in CategoriaProducto.query.all():
            categorias_dict[categoria.nombre] = categoria
            print(f"  ✓ Categoría: {categoria.nombre}")

        # 3. Crear Unidades de Medida (ya existen)
        print("\n[*] Verificando unidades de medida...")
        unidades_dict = {}
        for unidad in UnidadMedida.query.all():
            unidades_dict[unidad.codigo] = unidad
            print(f"  ✓ Unidad: {unidad.codigo} - {unidad.nombre}")

        # 4. Crear Proveedores
        print("\n[*] Creando proveedores...")
        proveedores_data = [
            {
                "nombre": "PROVEEDORA INDUSTRIAL S.A.",
                "contacto": "Juan Pérez",
                "telefono": "555-0001",
                "email": "juan@proveedora.com",
            },
            {
                "nombre": "DISTRIBUIDORA GENERAL",
                "contacto": "María García",
                "telefono": "555-0002",
                "email": "maria@distribuidora.com",
            },
            {
                "nombre": "SUMINISTROS QUIMICOS S.A.",
                "contacto": "Carlos López",
                "telefono": "555-0003",
                "email": "carlos@quimicos.com",
            },
            {
                "nombre": "COMERCIAL IMPORTADORA",
                "contacto": "Ana Martínez",
                "telefono": "555-0004",
                "email": "ana@importadora.com",
            },
        ]

        proveedores_dict = {}
        for prov_data in proveedores_data:
            proveedor = Proveedor.query.filter_by(nombre=prov_data["nombre"]).first()
            if not proveedor:
                proveedor = Proveedor(
                    nombre=prov_data["nombre"],
                    contacto_principal=prov_data["contacto"],
                    telefono=prov_data["telefono"],
                    email=prov_data["email"],
                    activo=True,
                )
                db.session.add(proveedor)
                print(f"  ✓ Proveedor: {proveedor.nombre}")
            proveedores_dict[prov_data["nombre"]] = proveedor

        db.session.commit()

        # 5. Crear Ubicaciones
        print("\n[*] Creando ubicaciones...")
        ubicaciones_data = [
            {"codigo": "A1", "nombre": "Almacén Principal - Pasillo A Repisa 1"},
            {"codigo": "A2", "nombre": "Almacén Principal - Pasillo A Repisa 2"},
            {"codigo": "B1", "nombre": "Almacén Principal - Pasillo B Repisa 1"},
            {"codigo": "B2", "nombre": "Almacén Principal - Pasillo B Repisa 2"},
            {"codigo": "C1", "nombre": "Bodega de Seguridad - Pasillo C"},
            {"codigo": "FRIO", "nombre": "Almacén Refrigerado"},
        ]

        ubicaciones_dict = {}
        for ubi_data in ubicaciones_data:
            ubicacion = Ubicacion.query.filter_by(codigo=ubi_data["codigo"]).first()
            if not ubicacion:
                ubicacion = Ubicacion(
                    codigo=ubi_data["codigo"], nombre=ubi_data["nombre"], activo=True
                )
                db.session.add(ubicacion)
                print(f"  ✓ Ubicación: {ubi_data['codigo']} - {ubi_data['nombre']}")
            ubicaciones_dict[ubi_data["codigo"]] = ubicacion

        db.session.commit()

        # 6. Crear Productos
        print("\n[*] Creando productos...")
        productos_data = [
            {
                "sku": "PROD-001",
                "nombre": "Desinfectante Liquido Lysol",
                "descripcion": "Desinfectante de gran efectividad contra bacterias y virus",
                "marca": "Lysol",
                "categoria": "Limpieza",
                "unidad": "Lt",
                "stock_minimo": 10,
                "stock_maximo": 100,
                "costo_unitario": 8.50,
                "proveedor": "PROVEEDORA INDUSTRIAL S.A.",
            },
            {
                "sku": "PROD-002",
                "nombre": "Cloro en Polvo CIF",
                "descripcion": "Polvo desinfectante para pisos y superficies",
                "marca": "CIF",
                "categoria": "Limpieza",
                "unidad": "Kg",
                "stock_minimo": 5,
                "stock_maximo": 50,
                "costo_unitario": 12.00,
                "proveedor": "DISTRIBUIDORA GENERAL",
            },
            {
                "sku": "PROD-003",
                "nombre": "Fabuloso Aroma Fresco",
                "descripcion": "Limpiador multiusos con aroma fresco",
                "marca": "Fabuloso",
                "categoria": "Limpieza",
                "unidad": "Lt",
                "stock_minimo": 15,
                "stock_maximo": 80,
                "costo_unitario": 6.75,
                "proveedor": "SUMINISTROS QUIMICOS S.A.",
            },
            {
                "sku": "PROD-004",
                "nombre": "Papel Higiénico Premium",
                "descripcion": "Papel higiénico de 4 capas, alta calidad",
                "marca": None,
                "categoria": "Oficina",
                "unidad": "Cj",
                "stock_minimo": 20,
                "stock_maximo": 200,
                "costo_unitario": 45.00,
                "proveedor": "COMERCIAL IMPORTADORA",
            },
            {
                "sku": "PROD-005",
                "nombre": "Escoba Industrial",
                "descripcion": "Escoba resistente para uso continuo",
                "marca": None,
                "categoria": "Herramientas",
                "unidad": "Pza",
                "stock_minimo": 3,
                "stock_maximo": 20,
                "costo_unitario": 35.00,
                "proveedor": "PROVEEDORA INDUSTRIAL S.A.",
            },
            {
                "sku": "PROD-006",
                "nombre": "Mascarilla Quirúrgica",
                "descripcion": "Caja de 50 mascarillas quirúrgicas desechables",
                "marca": None,
                "categoria": "Seguridad",
                "unidad": "Cj",
                "stock_minimo": 10,
                "stock_maximo": 100,
                "costo_unitario": 25.00,
                "proveedor": "COMERCIAL IMPORTADORA",
            },
            {
                "sku": "PROD-007",
                "nombre": "Guantes de Vinilo",
                "descripcion": "Caja de 100 pares de guantes de vinilo",
                "marca": None,
                "categoria": "Seguridad",
                "unidad": "Cj",
                "stock_minimo": 5,
                "stock_maximo": 50,
                "costo_unitario": 18.50,
                "proveedor": "DISTRIBUIDORA GENERAL",
            },
            {
                "sku": "PROD-008",
                "nombre": "Herramienta Mantenimiento Mix",
                "descripcion": "Kit de herramientas básicas de mantenimiento",
                "marca": None,
                "categoria": "Mantenimiento",
                "unidad": "Pza",
                "stock_minimo": 2,
                "stock_maximo": 15,
                "costo_unitario": 65.00,
                "proveedor": "PROVEEDORA INDUSTRIAL S.A.",
            },
        ]

        for prod_data in productos_data:
            producto = Producto.query.filter_by(sku=prod_data["sku"]).first()
            if not producto:
                marca = (
                    marcas_dict.get(prod_data["marca"]) if prod_data["marca"] else None
                )
                categoria = categorias_dict.get(prod_data["categoria"])
                unidad = unidades_dict.get(prod_data["unidad"])
                proveedor = proveedores_dict.get(prod_data["proveedor"])

                if categoria and unidad:
                    producto = Producto(
                        sku=prod_data["sku"],
                        nombre=prod_data["nombre"],
                        descripcion=prod_data["descripcion"],
                        marca_id=marca.id if marca else None,
                        categoria_id=categoria.id,
                        unidad_medida_id=unidad.id,
                        stock_minimo=prod_data["stock_minimo"],
                        stock_maximo=prod_data["stock_maximo"],
                        costo_unitario=prod_data["costo_unitario"],
                        costo_promedio=prod_data["costo_unitario"],
                        activo=True,
                    )
                    db.session.add(producto)
                    print(f"  ✓ Producto: {prod_data['sku']} - {prod_data['nombre']}")

        db.session.commit()

        # 7. Crear Lotes con inventario
        print("\n[*] Creando lotes e inventario...")
        lotes_created = 0

        for producto in Producto.query.limit(5).all():  # Primeros 5 productos
            ubicacion = list(ubicaciones_dict.values())[0]

            # Crear 2 lotes por producto
            for i in range(1, 3):
                lote_number = f"LOTE-{producto.id}-{i:04d}"

                lote = Lote.query.filter_by(numero_lote=lote_number).first()
                if not lote:
                    fecha_entrada = datetime.now() - timedelta(days=30 - i * 10)
                    lote = Lote(
                        numero_lote=lote_number,
                        producto_id=producto.id,
                        cantidad_inicial=producto.stock_maximo // 2,
                        cantidad_actual=producto.stock_maximo // 2,
                        ubicacion_id=ubicacion.id,
                        fecha_vencimiento=fecha_entrada + timedelta(days=180),
                        fecha_entrada=fecha_entrada,
                        fecha_salida=None,
                        ubicacion_salida=None,
                        proveedor=list(proveedores_dict.values())[
                            i % len(proveedores_dict)
                        ],
                        lote_origen="EXT-IMPORT",
                        activo=True,
                    )
                    db.session.add(lote)
                    lotes_created += 1
                    print(f"  ✓ Lote: {lote_number} - Stock: {lote.cantidad_actual}")

        db.session.commit()

        # Resumen final
        print("\n" + "=" * 70)
        print("RESUMEN DE DATOS CARGADOS")
        print("=" * 70)
        print(f"✓ Marcas: {Marca.query.count()}")
        print(f"✓ Proveedores: {Proveedor.query.count()}")
        print(f"✓ Ubicaciones: {Ubicacion.query.count()}")
        print(f"✓ Productos: {Producto.query.count()}")
        print(f"✓ Lotes: {Lote.query.count()}")
        print(f"✓ Categorías: {CategoriaProducto.query.count()}")
        print(f"✓ Unidades de Medida: {UnidadMedida.query.count()}")
        print("\n✅ Datos de muestra cargados correctamente")
        print("=" * 70 + "\n")


if __name__ == "__main__":
    try:
        load_sample_data()
    except Exception as e:
        print(f"\n❌ Error al cargar datos: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
