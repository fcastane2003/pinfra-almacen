from app import app, db
from src.models import Producto

with app.app_context():
    # Obtener todos los productos ordenados por SKU
    productos = Producto.query.order_by(Producto.sku).all()

    print(f"{'='*100}")
    print(f"MAPEO DE PRODUCTOS - SKU vs NOMBRE")
    print(f"{'='*100}\n")
    print(f"{'SKU':<15} {'NOMBRE':<80}")
    print(f"{'-'*100}")

    for producto in productos:
        print(f"{producto.sku:<15} {producto.nombre:<80}")

    print(f"\n{'='*100}")
    print(f"TOTAL: {len(productos)} productos")
    print(f"{'='*100}")
