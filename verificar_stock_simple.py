import sys
from app import create_app
from src.models import db
from src.models.inventario import Producto, MovimientoInventario
from src.models.compras import Factura

app = create_app()

with app.app_context():
    fac = Factura.query.filter_by(numero="FAC-INICIAL").first()
    if fac:
        print(f"FAC-INICIAL encontrada. ID: {fac.id}, Estado: {fac.estado}")
        print(f"Total detalles: {len(fac.detalles)}")
        
        # Mostrar primeros 10
        for i, d in enumerate(fac.detalles[:10]):
            p = Producto.query.get(d.producto_id)
            print(f"  {p.sku}: Detalle={d.cantidad}, Stock_actual={p.stock_actual}")
        
        # Totales
        total_det = sum(float(d.cantidad) for d in fac.detalles)
        total_stock = sum(float(p.stock_actual) for p in db.session.query(Producto).all())
        
        print(f"\nTotales:")
        print(f"  Cantidad total en detalles: {total_det}")
        print(f"  Stock total en BD: {total_stock}")
        print(f"  Relacion (stock/detalles): {total_stock/total_det:.2f}x")
        
        if total_stock/total_det > 1.5:
            print("  ADVERTENCIA: Stock parece estar DUPLICADO")
