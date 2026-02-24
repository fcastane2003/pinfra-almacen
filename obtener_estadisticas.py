from app import app, db
from src.models.inventario import Producto
from src.models.requisiciones import Requisicion
from src.models.compras import OrdenCompra
from src.models.usuarios import Usuario

with app.app_context():
    print("=== ESTADISTICAS DE DATOS ===\n")
    print(f"✓ Productos: {Producto.query.count()}")
    print(f"✓ Requisiciones: {Requisicion.query.count()}")
    print(f"✓ Órdenes de Compra: {OrdenCompra.query.count()}")
    print(f"✓ Usuarios: {Usuario.query.count()}")

    # Intentar contar proveedores desde tabla si existe
    try:
        proveedores = db.session.query(db.text("COUNT(*) FROM proveedores")).scalar()
        print(f"✓ Proveedores: {proveedores}")
    except:
        print("✓ Proveedores: (tabla no accesible)")

    print("\n=== REQUISICIONES POR ESTADO ===")
    estados = (
        db.session.query(Requisicion.estado, db.func.count(Requisicion.id))
        .group_by(Requisicion.estado)
        .all()
    )
    for estado, cantidad in estados:
        print(f"  {estado}: {cantidad}")

    print("\n=== ORDENES DE COMPRA POR ESTADO ===")
    estados_oc = (
        db.session.query(OrdenCompra.estado, db.func.count(OrdenCompra.id))
        .group_by(OrdenCompra.estado)
        .all()
    )
    for estado, cantidad in estados_oc:
        print(f"  {estado}: {cantidad}")
