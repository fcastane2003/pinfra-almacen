import sys, os

sys.path.insert(0, os.getcwd())
from app import create_app
from src.models.inventario import Producto, UnidadMedida

app = create_app()
with app.app_context():
    p = Producto.query.filter(Producto.unidad_id != None).first()
    if not p:
        print("NO_PRODUCT_WITH_UNIDAD")
    else:
        um = p.unidad_medida
        print("PRODUCT:", p.sku, p.id)
        print("UNIDAD TYPE:", type(um))
        print("HAS_ATTR_codigo:", hasattr(um, "codigo"))
        try:
            print("codigo:", getattr(um, "codigo"))
        except Exception as e:
            print("GETATTR_ERROR", e)
        print("DIR SAMPLE:", [a for a in dir(um) if not a.startswith("_")][:40])
