#!/usr/bin/env python3
"""Script simple para cargar productos y datos de muestra"""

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

with app.app_context():
    print("\n" + "=" * 70)
    print("POPULANDO BASE DE DATOS CON DATOS DE MUESTRA")
    print("=" * 70)

    # Obtener datos existentes
    print("\n[*] Recuperando datos existentes...")
    categorias = {c.nombre: c for c in CategoriaProducto.query.all()}
    unidades = {u.codigo: u for u in UnidadMedida.query.all()}

    # Crear proveedores
    print("\n[*] Creando proveedores...")
    proveedores_data = [
        {
            "codigo": "PROV001",
            "nombre": "PROVEEDORA INDUSTRIAL S.A.",
            "contacto": "Juan Perez",
            "telefono": "555-0001",
        },
        {
            "codigo": "PROV002",
            "nombre": "DISTRIBUIDORA GENERAL",
            "contacto": "Maria Garcia",
            "telefono": "555-0002",
        },
        {
            "codigo": "PROV003",
            "nombre": "SUMINISTROS QUIMICOS",
            "contacto": "Carlos Lopez",
            "telefono": "555-0003",
        },
    ]

    proveedores = {}
    for prov_data in proveedores_data:
        prov = Proveedor.query.filter_by(nombre=prov_data["nombre"]).first()
        if not prov:
            prov = Proveedor(
                codigo=prov_data["codigo"],
                nombre=prov_data["nombre"],
                contacto=prov_data["contacto"],
                telefono=prov_data["telefono"],
                email=f"info@{prov_data['nombre'].lower().replace(' ', '')}.com",
                activo=True,
            )
            db.session.add(prov)
            print(f"  [+] {prov_data['nombre']}")
        proveedores[prov_data["nombre"]] = prov
    db.session.commit()

    # Crear ubicaciones
    print("\n[*] Creando ubicaciones...")
    ubicaciones_data = [
        {"codigo": "A1", "nombre": "Almacen A - Repisa 1"},
        {"codigo": "A2", "nombre": "Almacen A - Repisa 2"},
        {"codigo": "B1", "nombre": "Almacen B - Repisa 1"},
    ]

    ubicaciones = {}
    for ub_data in ubicaciones_data:
        ub = Ubicacion.query.filter_by(codigo=ub_data["codigo"]).first()
        if not ub:
            ub = Ubicacion(
                codigo=ub_data["codigo"],
                nombre=ub_data["nombre"],
                activa=True,
            )
            db.session.add(ub)
            print(f"  [+] {ub_data['codigo']} - {ub_data['nombre']}")
        ubicaciones[ub_data["codigo"]] = ub
    db.session.commit()

    # Crear productos
    print("\n[*] Creando productos...")
    productos_data = [
        {
            "sku": "P001",
            "nombre": "Desinfectante Lysol 1L",
            "categoria": "Limpieza",
            "unidad": "Lt",
            "precio": 5.50,
            "stock_minimo": 10,
            "stock_maximo": 100,
        },
        {
            "sku": "P002",
            "nombre": "Cloro en Polvo 1Kg",
            "categoria": "Limpieza",
            "unidad": "Kg",
            "precio": 8.00,
            "stock_minimo": 5,
            "stock_maximo": 50,
        },
        {
            "sku": "P003",
            "nombre": "Papel Higienico x24",
            "categoria": "Oficina",
            "unidad": "Pza",
            "precio": 12.99,
            "stock_minimo": 20,
            "stock_maximo": 200,
        },
        {
            "sku": "P004",
            "nombre": "Escoba Industrial",
            "categoria": "Limpieza",
            "unidad": "Pza",
            "precio": 4.99,
            "stock_minimo": 5,
            "stock_maximo": 30,
        },
        {
            "sku": "P005",
            "nombre": "Mascarilla Quirurgica x50",
            "categoria": "Seguridad",
            "unidad": "Pza",
            "precio": 9.99,
            "stock_minimo": 10,
            "stock_maximo": 100,
        },
    ]

    productos = {}
    for prod_data in productos_data:
        prod = Producto.query.filter_by(sku=prod_data["sku"]).first()
        if not prod:
            prod = Producto(
                sku=prod_data["sku"],
                nombre=prod_data["nombre"],
                categoria_id=categorias[prod_data["categoria"]].id,
                unidad_medida_id=unidades[prod_data["unidad"]].id,
                costo_unitario=prod_data["precio"],
                stock_minimo=prod_data["stock_minimo"],
                stock_maximo=prod_data["stock_maximo"],
                activo=True,
            )
            db.session.add(prod)
            db.session.flush()
            print(f"  [+] {prod_data['sku']} - {prod_data['nombre']}")
        productos[prod_data["sku"]] = prod
    db.session.commit()

    # Crear lotes
    print("\n[*] Creando lotes...")
    lote_counter = 1
    for sku, prod in productos.items():
        for i in range(2):
            codigo_lote = f"LOT-{prod.id}-{str(lote_counter).zfill(4)}"
            lote = Lote.query.filter_by(codigo_lote=codigo_lote).first()
            if not lote:
                cantidad = 25 + (i * 10)
                fecha_entrada = datetime.now() - timedelta(days=30 - i * 15)
                lote = Lote(
                    codigo_lote=codigo_lote,
                    producto_id=prod.id,
                    ubicacion_id=ubicaciones[
                        list(ubicaciones.keys())[i % len(ubicaciones)]
                    ].id,
                    cantidad_inicial=cantidad,
                    cantidad_disponible=cantidad,
                    fecha_entrada=fecha_entrada.date(),
                    fecha_vencimiento=(fecha_entrada + timedelta(days=365)).date(),
                    origen="inicial",
                    costo_unitario=float(prod.costo_unitario) * 0.6,
                )
                db.session.add(lote)
                lote_counter += 1
    db.session.commit()

    # Resumen
    print("\n" + "=" * 70)
    print("RESUMEN DE DATOS:")
    print(f"[OK] Productos: {Producto.query.count()}")
    print(f"[OK] Lotes: {Lote.query.count()}")
    print(f"[OK] Ubicaciones: {Ubicacion.query.count()}")
    print(f"[OK] Proveedores: {Proveedor.query.count()}")
    print("\nBase de datos poblada correctamente!")
    print("=" * 70 + "\n")
