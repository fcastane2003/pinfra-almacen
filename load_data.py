from app import app, db
from src.models import (
    Rol,
    Usuario,
    Area,
    Turno,
    Marca,
    CategoriaProducto,
    UnidadMedida,
    Producto,
    Proveedor,
)

with app.app_context():
    print("[*] Cargando datos...")

    if Turno.query.count() == 0:
        db.session.add_all(
            [
                Turno(nombre="Matutino", hora_inicio="07:00", hora_fin="15:00"),
                Turno(nombre="Vespertino", hora_inicio="15:00", hora_fin="23:00"),
            ]
        )
        db.session.commit()
        print("[OK] Turnos")

    if Area.query.count() == 0:
        db.session.add_all(
            [
                Area(nombre="General"),
                Area(nombre="Servicios Generales"),
                Area(nombre="Mantenimiento"),
            ]
        )
        db.session.commit()
        print("[OK] Areas")

    if Rol.query.count() <= 1:
        db.session.add_all(
            [
                Rol(codigo="SUPERVISOR", nombre="Supervisor", nivel_jerarquia=2),
                Rol(codigo="ALMACENERO", nombre="Almacenero", nivel_jerarquia=3),
                Rol(codigo="USUARIO", nombre="Usuario", nivel_jerarquia=4),
            ]
        )
        db.session.commit()
        print("[OK] Roles")

    if CategoriaProducto.query.count() == 0:
        db.session.add_all(
            [
                CategoriaProducto(nombre="Articulos de Limpieza"),
                CategoriaProducto(nombre="Papel y Carton"),
                CategoriaProducto(nombre="Equipos"),
                CategoriaProducto(nombre="Suministros"),
            ]
        )
        db.session.commit()
        print("[OK] Categorias")

    if UnidadMedida.query.count() == 0:
        db.session.add_all(
            [
                UnidadMedida(nombre="Unidad", codigo="U"),
                UnidadMedida(nombre="Kilogramo", codigo="kg"),
                UnidadMedida(nombre="Litro", codigo="L"),
                UnidadMedida(nombre="Metro", codigo="m"),
                UnidadMedida(nombre="Caja", codigo="Caja"),
            ]
        )
        db.session.commit()
        print("[OK] Unidades")

    if Marca.query.count() == 0:
        db.session.add_all(
            [
                Marca(nombre="Generica"),
                Marca(nombre="3M"),
                Marca(nombre="Procter & Gamble"),
                Marca(nombre="Kimberly-Clark"),
            ]
        )
        db.session.commit()
        print("[OK] Marcas")

    if Producto.query.count() == 0:
        cat = CategoriaProducto.query.first()
        marca = Marca.query.first()
        unidad = UnidadMedida.query.first()

        db.session.add_all(
            [
                Producto(
                    sku="PROD001",
                    nombre="Detergente",
                    categoria_id=cat.id,
                    marca_id=marca.id,
                    unidad_medida_id=unidad.id,
                    stock_minimo=10,
                    stock_maximo=100,
                    stock_actual=50,
                    costo_unitario=15.50,
                ),
                Producto(
                    sku="PROD002",
                    nombre="Papel",
                    categoria_id=cat.id,
                    marca_id=marca.id,
                    unidad_medida_id=unidad.id,
                    stock_minimo=20,
                    stock_maximo=200,
                    stock_actual=100,
                    costo_unitario=2.50,
                ),
                Producto(
                    sku="PROD003",
                    nombre="Escoba",
                    categoria_id=cat.id,
                    marca_id=marca.id,
                    unidad_medida_id=unidad.id,
                    stock_minimo=5,
                    stock_maximo=50,
                    stock_actual=25,
                    costo_unitario=8.00,
                ),
                Producto(
                    sku="PROD004",
                    nombre="Guantes",
                    categoria_id=cat.id,
                    marca_id=marca.id,
                    unidad_medida_id=unidad.id,
                    stock_minimo=10,
                    stock_maximo=100,
                    stock_actual=60,
                    costo_unitario=12.00,
                ),
                Producto(
                    sku="PROD005",
                    nombre="Desinfectante",
                    categoria_id=cat.id,
                    marca_id=marca.id,
                    unidad_medida_id=unidad.id,
                    stock_minimo=15,
                    stock_maximo=150,
                    stock_actual=80,
                    costo_unitario=18.50,
                ),
            ]
        )
        db.session.commit()
        print("[OK] Productos")

    if Proveedor.query.count() == 0:
        db.session.add_all(
            [
                Proveedor(
                    codigo="PROV001",
                    nombre="Distribuidor Nacional",
                    contacto="Juan Lopez",
                ),
                Proveedor(
                    codigo="PROV002",
                    nombre="Quimicos SA",
                    contacto="Maria Garcia",
                ),
                Proveedor(
                    codigo="PROV003",
                    nombre="Suministros",
                    contacto="Carlos Rodriguez",
                ),
            ]
        )
        db.session.commit()
        print("[OK] Proveedores")

    print("[OK] Completo")
