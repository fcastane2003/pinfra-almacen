import sys, os

sys.path.append(os.getcwd())
from src.models.inventario import Producto
from app import app

with app.app_context():
    p = Producto.query.first()
    if not p:
        print("No product found")
    else:
        u = p.unidad
        print("Producto id:", p.id, "sku:", p.sku)
        print("Unidad object:", type(u))
        print("Has codigo attribute:", hasattr(u, "codigo"))
        try:
            print("codigo value:", u.codigo)
        except Exception as e:
            print("Error accessing codigo:", e)
        print("Unidad __dict__:", getattr(u, "__dict__", {}))
