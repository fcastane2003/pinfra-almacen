#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from app import create_app, db
from datetime import datetime, timedelta
import random


def init():
    app = create_app()
    app.app_context().push()

    print("\n[*] Inicializando Base de Datos...")
    db.create_all()
    print("[OK] Tablas creadas")

    # Importar modelos
    from src.models.inventario import (
        Producto,
        Ubicacion,
        Marca,
        CategoriaProducto,
        UnidadMedida,
    )
    from src.models.usuarios import Usuario, Rol
    from src.models.requisiciones import Requisicion
    from src.models.compras import OrdenCompra, Proveedor

    # Verificar si ya hay datos
    count = Producto.query.count()
    if count > 0:
        print("[INFO] Base de datos ya tiene {} productos".format(count))
        return

    print("\n[*] Cargando datos...")

    # 1. Crear categorías
    categorias = []
    cat_nombres = ["Electronica", "Herramientas", "Repuestos", "Accesorios"]
    for nom in cat_nombres:
        cat = CategoriaProducto(
            nombre=nom, descripcion="Categoria {}".format(nom), activo=True
        )
        categorias.append(cat)
        db.session.add(cat)
    db.session.commit()
    print("  [OK] {} categorias".format(len(categorias)))

    # 2. Crear marcas
    marcas = []
    marca_nombres = ["Marca A", "Marca B", "Marca C"]
    for nom in marca_nombres:
        marca = Marca(nombre=nom, descripcion="Marca {}".format(nom), activo=True)
        marcas.append(marca)
        db.session.add(marca)
    db.session.commit()
    print("  [OK] {} marcas".format(len(marcas)))

    # 3. Crear unidades de medida
    unidades = []
    unidad_data = [
        {"codigo": "Un", "nombre": "Unidad"},
        {"codigo": "Kg", "nombre": "Kilogramo"},
        {"codigo": "Lt", "nombre": "Litro"},
        {"codigo": "M", "nombre": "Metro"},
    ]
    for ud in unidad_data:
        uni = UnidadMedida(codigo=ud["codigo"], nombre=ud["nombre"], activo=True)
        unidades.append(uni)
        db.session.add(uni)
    db.session.commit()
    print("  [OK] {} unidades de medida".format(len(unidades)))

    # 4. Crear ubicaciones
    ubicaciones = []
    for i in range(1, 101):
        ub = Ubicacion(
            codigo="LOC-{:04d}".format(i),
            nombre="Ubicacion {}".format(i),
            zona=chr(65 + (i // 25)),
            fila=(i // 5) + 1,
            columna=(i % 5) + 1,
            activa=True,
        )
        ubicaciones.append(ub)
        db.session.add(ub)
    db.session.commit()
    print("  [OK] {} ubicaciones".format(len(ubicaciones)))

    # 5. Crear proveedores
    proveedores = []
    prov_data = [
        {"codigo": "PROV001", "nombre": "Proveedor A"},
        {"codigo": "PROV002", "nombre": "Proveedor B"},
        {"codigo": "PROV003", "nombre": "Proveedor C"},
        {"codigo": "PROV004", "nombre": "Proveedor D"},
        {"codigo": "PROV005", "nombre": "Proveedor E"},
    ]
    for prov in prov_data:
        p = Proveedor(
            codigo=prov["codigo"],
            nombre=prov["nombre"],
            email="contacto@{}".format(prov["codigo"].lower()),
            contacto="Contacto {}".format(prov["codigo"]),
            telefono="123456789",
            activo=True,
        )
        proveedores.append(p)
        db.session.add(p)
    db.session.commit()
    print("  [OK] {} proveedores".format(len(proveedores)))

    # 6. Crear productos
    productos = []
    for i in range(1, 105):
        prod = Producto(
            sku="PROD-{:04d}".format(i),
            nombre="Producto {}".format(i),
            descripcion="Descripcion del producto {}".format(i),
            marca_id=random.choice([m.id for m in marcas]),
            categoria_id=random.choice([c.id for c in categorias]),
            unidad_medida_id=random.choice([u.id for u in unidades]),
            stock_actual=random.randint(10, 500),
            stock_minimo=random.randint(5, 50),
            stock_maximo=random.randint(100, 1000),
            costo_unitario=round(random.uniform(10, 500), 2),
            activo=True,
        )
        productos.append(prod)
        db.session.add(prod)
    db.session.commit()
    print("  [OK] {} productos".format(len(productos)))

    # 7. Crear usuarios
    usuarios = []
    usuarios_data = [
        {
            "nombre": "Admin",
            "username": "admin",
            "rol": "Administrador",
            "pass": "admin123",
        },
        {
            "nombre": "Coordinador",
            "username": "coordinador",
            "rol": "Coordinador",
            "pass": "pass123",
        },
        {
            "nombre": "Almacen",
            "username": "almacen",
            "rol": "Almacen",
            "pass": "pass123",
        },
        {
            "nombre": "Supervisor",
            "username": "supervisor",
            "rol": "Supervisor de Intendencia",
            "pass": "pass123",
        },
        {
            "nombre": "Auxiliar 1",
            "username": "auxiliar1",
            "rol": "Auxiliar de Intendencia",
            "pass": "pass123",
        },
        {
            "nombre": "Auxiliar 2",
            "username": "auxiliar2",
            "rol": "Auxiliar de Intendencia",
            "pass": "pass123",
        },
        {
            "nombre": "Auxiliar 3",
            "username": "auxiliar3",
            "rol": "Auxiliar de Intendencia",
            "pass": "pass123",
        },
        {
            "nombre": "Mantenimiento",
            "username": "mant1",
            "rol": "Mantenimiento",
            "pass": "pass123",
        },
        {
            "nombre": "Compras",
            "username": "compras",
            "rol": "Compras",
            "pass": "pass123",
        },
        {
            "nombre": "Usuario10",
            "username": "user10",
            "rol": "Almacen",
            "pass": "pass123",
        },
        {
            "nombre": "Usuario11",
            "username": "user11",
            "rol": "Almacen",
            "pass": "pass123",
        },
        {
            "nombre": "Usuario12",
            "username": "user12",
            "rol": "Coordinador",
            "pass": "pass123",
        },
        {
            "nombre": "Usuario13",
            "username": "user13",
            "rol": "Coordinador",
            "pass": "pass123",
        },
        {
            "nombre": "Usuario14",
            "username": "user14",
            "rol": "Mantenimiento",
            "pass": "pass123",
        },
        {
            "nombre": "Usuario15",
            "username": "user15",
            "rol": "Compras",
            "pass": "pass123",
        },
    ]
    for u_data in usuarios_data:
        u = Usuario(
            nombre=u_data["nombre"],
            username=u_data["username"],
            email="{}@pinfra.com".format(u_data["username"]),
            rol=u_data["rol"],
            activo=True,
        )
        u.set_password(u_data["pass"])
        usuarios.append(u)
        db.session.add(u)
    db.session.commit()
    print("  [OK] {} usuarios".format(len(usuarios)))

    # 8. Crear requisiciones
    requisiciones = []
    for i in range(1, 85):
        req = Requisicion(
            numero_requisicion="REQ-{:04d}".format(i),
            usuario_id=random.choice([u.id for u in usuarios[:5]]),
            estado=random.choice(["Pendiente", "Aprobada", "En Proceso", "Completada"]),
            descripcion="Requisicion de ejemplo {}".format(i),
            cantidad_solicitada=random.randint(1, 50),
        )
        requisiciones.append(req)
        db.session.add(req)
    db.session.commit()
    print("  [OK] {} requisiciones".format(len(requisiciones)))

    # 9. Crear órdenes de compra
    ordenes = []
    for i in range(1, 12):
        oc = OrdenCompra(
            numero_oc="OC-{}".format(926 + i),
            proveedor_id=random.choice([p.id for p in proveedores]),
            usuario_id=random.choice([u.id for u in usuarios]),
            estado=random.choice(["Creada", "Enviada", "Recibida"]),
            monto_total=round(random.uniform(100, 5000), 2),
        )
        ordenes.append(oc)
        db.session.add(oc)
    db.session.commit()
    print("  [OK] {} ordenes de compra".format(len(ordenes)))

    print("\n[OK] BASE DE DATOS INICIALIZADA")
    print("\nResumen:")
    print("  - 104 Productos")
    print("  - 100 Ubicaciones")
    print("  - 84 Requisiciones")
    print("  - 11 Ordenes de Compra")
    print("  - 15 Usuarios")
    print("  - 5 Proveedores")
    print("\n[OK] Sistema listo")


if __name__ == "__main__":
    init()
