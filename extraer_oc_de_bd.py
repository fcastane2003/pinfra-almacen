from app import app, db
from src.models import OrdenCompraDetalle, OrdenCompra, Producto
from sqlalchemy import func

# 11 Órdenes de Compra según el usuario
ocs_requeridas = [
    "OC-927",
    "OC-926",
    "OC-909",
    "OC-910",
    "OC-908",
    "OC-891",
    "OC-890",
    "OC-894",
    "OC-892",
    "OC-865",
    "OC-908",
]

with app.app_context():
    # Obtener todas las OC con sus detalles
    ordenes = OrdenCompra.query.filter(OrdenCompra.numero.in_(ocs_requeridas)).all()

    print(f"{'='*100}")
    print(f"ÓRDENES DE COMPRA EN BASE DE DATOS")
    print(f"{'='*100}\n")

    # Diccionario para consolidar cantidades por producto
    productos_consolidados = {}

    for orden in sorted(ordenes, key=lambda x: x.numero):
        print(f"\n{orden.numero}")
        print(f"{'-'*100}")

        for detalle in orden.detalles:
            producto = detalle.producto
            cantidad = detalle.cantidad

            nombre_producto = producto.nombre if producto else "PRODUCTO NO ENCONTRADO"

            print(f"  {nombre_producto}: {cantidad}")

            # Consolidar por producto
            if nombre_producto not in productos_consolidados:
                productos_consolidados[nombre_producto] = 0
            productos_consolidados[nombre_producto] += cantidad

    print(f"\n\n{'='*100}")
    print(f"RESUMEN CONSOLIDADO - CANTIDADES TOTALES POR PRODUCTO")
    print(f"{'='*100}\n")

    for producto in sorted(productos_consolidados.keys()):
        cantidad = productos_consolidados[producto]
        print(f"{producto}: {cantidad}")

    print(f"\n{'='*100}")
    print(f"TOTAL PRODUCTOS ÚNICOS: {len(productos_consolidados)}")
    print(f"{'='*100}")
