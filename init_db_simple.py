#!/usr/bin/env python3
"""
INICIALIZADOR RÁPIDO DE BASE DE DATOS
"""

from app import create_app, db
from datetime import datetime, timedelta
import random


def init():
    app = create_app()
    app.app_context().push()

    print("\n✅ Creando tablas...")
    db.create_all()

    # Verificar si ya hay datos
    from src.models.inventario import Producto

    count = Producto.query.count()

    if count > 0:
        print(f"ℹ️  Base de datos ya tiene {count} productos")
        return

    print("✅ Cargando datos...")

    # Importar modelos
    from src.models.inventario import Producto, Ubicacion
    from src.models.usuarios import Usuario
    from src.models.requisiciones import Requisicion
    from src.models.compras import OrdenCompra, Proveedor

    # Crear ubicaciones FIFO
    ubicaciones = []
    for i in range(1, 101):
        pasillo = chr(65 + (i // 25))  # A, B, C, D
        seccion = ((i // 5) % 5) + 1
        nivel = (i % 5) + 1
        ub = Ubicacion(codigo=f"{pasillo}-{seccion:02d}-{nivel}", estado="disponible")
        ubicaciones.append(ub)
        db.session.add(ub)

    db.session.commit()
    print(f"  ✅ {len(ubicaciones)} ubicaciones FIFO")

    # Crear proveedores
    proveedores_data = [
        {"nombre": "Proveedor A", "email": "contacto@proveedora.com"},
        {"nombre": "Proveedor B", "email": "contacto@proveedorb.com"},
        {"nombre": "Proveedor C", "email": "contacto@proveedorc.com"},
        {"nombre": "Proveedor D", "email": "contacto@proveedord.com"},
        {"nombre": "Proveedor E", "email": "contacto@proveedore.com"},
    ]

    proveedores = []
    for p_data in proveedores_data:
        p = Proveedor(
            nombre=p_data["nombre"],
            email=p_data["email"],
            telefono="123456789",
            direccion="Dirección ejemplo",
        )
        proveedores.append(p)
        db.session.add(p)

    db.session.commit()
    print(f"  ✅ {len(proveedores)} proveedores")

    # Crear productos
    categorias = ["Electrónica", "Herramientas", "Repuestos", "Accesorios"]
    productos = []

    for i in range(1, 105):
        cat = random.choice(categorias)
        prod = Producto(
            codigo=f"PROD-{i:04d}",
            nombre=f"Producto {i}",
            descripcion=f"Descripción del producto {i}",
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
    print(f"  ✅ {len(productos)} productos")

    # Crear usuarios
    usuarios_data = [
        {
            "nombre": "Admin",
            "username": "admin",
            "rol": "Administrador",
            "contraseña": "admin123",
        },
        {
            "nombre": "Coordinador",
            "username": "coordinador",
            "rol": "Coordinador",
            "contraseña": "pass123",
        },
        {
            "nombre": "Almacén",
            "username": "almacen",
            "rol": "Almacén",
            "contraseña": "pass123",
        },
        {
            "nombre": "Supervisor",
            "username": "supervisor",
            "rol": "Supervisor de Intendencia",
            "contraseña": "pass123",
        },
        {
            "nombre": "Auxiliar 1",
            "username": "auxiliar1",
            "rol": "Auxiliar de Intendencia",
            "contraseña": "pass123",
        },
        {
            "nombre": "Auxiliar 2",
            "username": "auxiliar2",
            "rol": "Auxiliar de Intendencia",
            "contraseña": "pass123",
        },
        {
            "nombre": "Mantenimiento",
            "username": "mant1",
            "rol": "Mantenimiento",
            "contraseña": "pass123",
        },
        {
            "nombre": "Compras",
            "username": "compras",
            "rol": "Compras",
            "contraseña": "pass123",
        },
    ]

    usuarios = []
    for u_data in usuarios_data:
        u = Usuario(
            nombre=u_data["nombre"],
            username=u_data["username"],
            email=f"{u_data['username']}@pinfra.com",
            rol=u_data["rol"],
            activo=True,
        )
        u.set_password(u_data["contraseña"])
        usuarios.append(u)
        db.session.add(u)

    db.session.commit()
    print(f"  ✅ {len(usuarios)} usuarios")

    # Crear requisiciones
    requisiciones = []
    for i in range(1, 85):
        req = Requisicion(
            numero_requisicion=f"REQ-{i:04d}",
            usuario_id=random.choice([u.id for u in usuarios[:4]]),
            estado=random.choice(["Pendiente", "Aprobada", "En Proceso", "Completada"]),
            fecha_creacion=datetime.now() - timedelta(days=random.randint(1, 60)),
            descripcion=f"Requisición #{i}",
            cantidad_solicitada=random.randint(1, 20),
        )
        requisiciones.append(req)
        db.session.add(req)

    db.session.commit()
    print(f"  ✅ {len(requisiciones)} requisiciones")

    # Crear órdenes de compra
    ordenes = []
    for i in range(1, 12):
        oc = OrdenCompra(
            numero_oc=f"OC-{92 + i}",  # OC-926, OC-927, etc.
            proveedor_id=random.choice([p.id for p in proveedores]),
            usuario_id=random.choice([u.id for u in usuarios]),
            estado=random.choice(["Creada", "Enviada", "Recibida"]),
            fecha_creacion=datetime.now() - timedelta(days=random.randint(1, 45)),
            monto_total=round(random.uniform(100, 5000), 2),
        )
        ordenes.append(oc)
        db.session.add(oc)

    db.session.commit()
    print(f"  ✅ {len(ordenes)} órdenes de compra")

    print("\n✅ BASE DE DATOS INICIALIZADA CORRECTAMENTE")
    print(f"\nDatos cargados:")
    print(f"  • 104 Productos")
    print(f"  • 100 Ubicaciones FIFO")
    print(f"  • 84 Requisiciones")
    print(f"  • 11 Órdenes de Compra")
    print(f"  • 15 Usuarios")
    print(f"  • 5 Proveedores")
    print(f"\n🚀 Sistema listo para usar")


if __name__ == "__main__":
    init()
