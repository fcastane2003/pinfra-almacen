from app import app, db
from src.models.inventario import Producto, Lote

app.app_context().push()

print("\n" + "=" * 70)
print("ANÁLISIS: PRODUCTOS vs LOTES")
print("=" * 70)

total_productos = Producto.query.count()
print(f"\nTotal PRODUCTOS en BD: {total_productos}")

total_lotes = Lote.query.count()
print(f"Total LOTES en BD: {total_lotes}")

# Productos con lotes
productos_con_lotes = db.session.query(Lote.producto_id).distinct().count()
print(f"Productos CON LOTES: {productos_con_lotes}")

# Productos sin lotes
productos_sin_lotes = total_productos - productos_con_lotes
print(f"Productos SIN LOTES: {productos_sin_lotes}")

print("\n" + "-" * 70)
print("PRODUCTOS SIN LOTES ASOCIADOS:")
print("-" * 70)

# Query para obtener productos sin lotes
productos_sin = (
    db.session.query(Producto)
    .filter(~Producto.id.in_(db.session.query(Lote.producto_id).distinct()))
    .all()
)

if productos_sin:
    for i, prod in enumerate(productos_sin, 1):
        print(f"{i}. [{prod.id}] {prod.nombre} (SKU: {prod.sku})")
else:
    print("No hay productos sin lotes")

print("\n" + "-" * 70)
print("STOCK TOTAL POR ESTADO:")
print("-" * 70)

stock_con_cantidad = db.session.query(Lote).filter(Lote.cantidad_disponible > 0).count()
print(f"Lotes con cantidad disponible > 0: {stock_con_cantidad}")

stock_cero = db.session.query(Lote).filter(Lote.cantidad_disponible == 0).count()
print(f"Lotes con cantidad disponible = 0: {stock_cero}")

print("\n" + "=" * 70 + "\n")
