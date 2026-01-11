#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from app import create_app, db
from datetime import datetime, timedelta
import random


def init():
    app = create_app()
    app.app_context().push()

    print("\n[*] Creando tablas...")
    db.create_all()
    print("[OK] Tablas creadas")

    # Verificar si ya hay datos
    from src.models.inventario import Producto

    count = Producto.query.count()

    if count > 0:
        print("[INFO] Base de datos ya tiene {} productos".format(count))
        return

    print("[*] Cargando datos...")

    # Importar modelos
    from src.models.inventario import Producto, Ubicacion
    from src.models.usuarios import Usuario
    from src.models.requisiciones import Requisicion
    from src.models.compras import OrdenCompra, Proveedor

    # Crear ubicaciones FIFO
    ubicaciones = []
    for i in range(1, 101):
        pasillo = chr(65 + (i // 25))
        seccion = ((i // 5) % 5) + 1
        nivel = (i % 5) + 1
        ub = Ubicacion(
            codigo="{}-{:02d}-{}".format(pasillo, seccion, nivel),
            nombre="Ubicacion {}-{:02d}-{}".format(pasillo, seccion, nivel),
            zona=pasillo,
            fila=seccion,
            columna=nivel,
            activa=True,
        )
        ubicaciones.append(ub)
        db.session.add(ub)

    db.session.commit()
    print("  [OK] {} ubicaciones FIFO".format(len(ubicaciones)))

    # Crear proveedores
    proveedores_data = [
        {
            "codigo": "PROV001",
            "nombre": "Proveedor A",
            "email": "contacto@proveedora.com",
            "contacto": "Contacto A",
        },
        {
            "codigo": "PROV002",
            "nombre": "Proveedor B",
            "email": "contacto@proveedorb.com",
            "contacto": "Contacto B",
        },
        {
            "codigo": "PROV003",
            "nombre": "Proveedor C",
            "email": "contacto@proveedorc.com",
            "contacto": "Contacto C",
        },
        {
            "codigo": "PROV004",
            "nombre": "Proveedor D",
            "email": "contacto@proveedord.com",
            "contacto": "Contacto D",
        },
        {
            "codigo": "PROV005",
            "nombre": "Proveedor E",
            "email": "contacto@proveedore.com",
            "contacto": "Contacto E",
        },
    ]

    proveedores = []
    for p_data in proveedores_data:
        p = Proveedor(
            codigo=p_data["codigo"],
            nombre=p_data["nombre"],
            email=p_data["email"],
            contacto=p_data["contacto"],
            telefono="123456789",
        )
        proveedores.append(p)
        db.session.add(p)

    db.session.commit()
    print("  [OK] {} proveedores".format(len(proveedores)))

    # Crear productos
    categorias = ["Electronica", "Herramientas", "Repuestos", "Accesorios"]
    productos = []

    for i in range(1, 105):
        cat = random.choice(categorias)
        prod = Producto(
            codigo="PROD-{:04d}".format(i),
            nombre="Producto {}".format(i),
            descripcion="Descripcion del producto {}".format(i),
            cantidad_stock=random.randint(10, 500),
            cantidad_minima=random.randint(5, 50),
            precio_unitario=round(random.uniform(10, 500), 2),
            categoria=cat,
            proveedor_id=random.choice([p.id for p in proveedores]),
            ubicacion_id=random.choice([u.id for u in ubicaciones]),
        )
        productos.append(prod)
        db.session.add(prod)

    db.session.commit()
    print("  [OK] {} productos".format(len(productos)))

    # Crear usuarios
    usuarios_data = [
        {
            "nombre": "Admin",
            "username": "admin",
            "rol": "Administrador",
            "contrasenya": "admin123",
        },
        {
            "nombre": "Coordinador",
            "username": "coordinador",
            "rol": "Coordinador",
            "contrasenya": "pass123",
        },
        {
            "nombre": "Almacen",
            "username": "almacen",
            "rol": "Almacen",
            "contrasenya": "pass123",
        },
        {
            "nombre": "Supervisor",
            "username": "supervisor",
            "rol": "Supervisor de Intendencia",
            "contrasenya": "pass123",
        },
        {
            "nombre": "Auxiliar 1",
            "username": "auxiliar1",
            "rol": "Auxiliar de Intendencia",
            "contrasenya": "pass123",
        },
        {
            "nombre": "Auxiliar 2",
            "username": "auxiliar2",
            "rol": "Auxiliar de Intendencia",
            "contrasenya": "pass123",
        },
        {
            "nombre": "Auxiliar 3",
            "username": "auxiliar3",
            "rol": "Auxiliar de Intendencia",
            "contrasenya": "pass123",
        },
        {
            "nombre": "Mantenimiento",
            "username": "mant1",
            "rol": "Mantenimiento",
            "contrasenya": "pass123",
        },
        {
            "nombre": "Compras",
            "username": "compras",
            "rol": "Compras",
            "contrasenya": "pass123",
        },
        {
            "nombre": "Usuario10",
            "username": "user10",
            "rol": "Almacen",
            "contrasenya": "pass123",
        },
        {
            "nombre": "Usuario11",
            "username": "user11",
            "rol": "Almacen",
            "contrasenya": "pass123",
        },
        {
            "nombre": "Usuario12",
            "username": "user12",
            "rol": "Coordinador",
            "contrasenya": "pass123",
        },
        {
            "nombre": "Usuario13",
            "username": "user13",
            "rol": "Coordinador",
            "contrasenya": "pass123",
        },
        {
            "nombre": "Usuario14",
            "username": "user14",
            "rol": "Mantenimiento",
            "contrasenya": "pass123",
        },
        {
            "nombre": "Usuario15",
            "username": "user15",
            "rol": "Compras",
            "contrasenya": "pass123",
        },
    ]

    usuarios = []
    for u_data in usuarios_data:
        u = Usuario(
            nombre=u_data["nombre"],
            username=u_data["username"],
            email="{}@pinfra.com".format(u_data["username"]),
            rol=u_data["rol"],
            activo=True,
        )
        u.set_password(u_data["contrasenya"])
        usuarios.append(u)
        db.session.add(u)

    db.session.commit()
    print("  [OK] {} usuarios".format(len(usuarios)))

    # Crear requisiciones
    requisiciones = []
    for i in range(1, 85):
        req = Requisicion(
            numero_requisicion="REQ-{:04d}".format(i),
            usuario_id=random.choice([u.id for u in usuarios[:4]]),
            estado=random.choice(["Pendiente", "Aprobada", "En Proceso", "Completada"]),
            fecha_creacion=datetime.now() - timedelta(days=random.randint(1, 60)),
            descripcion="Requisicion #{}".format(i),
            cantidad_solicitada=random.randint(1, 20),
        )
        requisiciones.append(req)
        db.session.add(req)

    db.session.commit()
    print("  [OK] {} requisiciones".format(len(requisiciones)))

    # Crear órdenes de compra
    ordenes = []
    for i in range(1, 12):
        oc = OrdenCompra(
            numero_oc="OC-{}".format(926 + i),
            proveedor_id=random.choice([p.id for p in proveedores]),
            usuario_id=random.choice([u.id for u in usuarios]),
            estado=random.choice(["Creada", "Enviada", "Recibida"]),
            fecha_creacion=datetime.now() - timedelta(days=random.randint(1, 45)),
            monto_total=round(random.uniform(100, 5000), 2),
        )
        ordenes.append(oc)
        db.session.add(oc)

    db.session.commit()
    print("  [OK] {} ordenes de compra".format(len(ordenes)))

    print("\n[OK] BASE DE DATOS INICIALIZADA CORRECTAMENTE")
    print("\nDatos cargados:")
    print("  - 104 Productos")
    print("  - 100 Ubicaciones FIFO")
    print("  - 84 Requisiciones")
    print("  - 11 Ordenes de Compra")
    print("  - 15 Usuarios")
    print("  - 5 Proveedores")
    print("\n[OK] Sistema listo para usar")


if __name__ == "__main__":
    init()
