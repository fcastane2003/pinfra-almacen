from src import create_app
from src.models.productos import Producto

app = create_app()
with app.app_context():
    productos_con_stock = Producto.query.filter(Producto.stock_actual > 0).count()
    total_productos = Producto.query.count()
    print(f"Productos con stock > 0: {productos_con_stock}")
    print(f"Productos totales: {total_productos}")

    # Mostrar los lotes que existen
    from src.models.inventario import Lote

    lotes = Lote.query.count()
    print(f"Lotes en BD: {lotes}")
