from app import app, db
from src.models.compras import OrdenCompra

app.app_context().push()

# Obtener una orden
orden = OrdenCompra.query.first()

if orden:
    print("DATOS EN LA BASE DE DATOS:")
    print(f"  total (field): {orden.total}")
    print(f"  total * 1.16: {float(orden.total) * 1.16 if orden.total else 'N/A'}")

    print("\nQUE DEBERÍA DEVOLVER LA API:")
    print(f"  total: {float(orden.total) if orden.total else 0.0}")
    print(f"  total_con_iva: {(float(orden.total) * 1.16) if orden.total else 0.0}")
else:
    print("No hay órdenes en la BD")
