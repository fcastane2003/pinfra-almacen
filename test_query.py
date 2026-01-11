from app import app, db
from src.models.compras import OrdenCompra, Proveedor, OrdenCompraDetalle
from sqlalchemy.orm import defer, joinedload

with app.app_context():
    try:
        q = OrdenCompra.query.options(
            joinedload(OrdenCompra.proveedor)
            .defer(Proveedor._contacto_encrypted)
            .defer(Proveedor._email_encrypted)
            .defer(Proveedor._telefono_encrypted)
            .defer(Proveedor._encrypted),
            joinedload(OrdenCompra.detalles).joinedload(OrdenCompraDetalle.producto),
        ).order_by(OrdenCompra.fecha_creacion.desc())

        r = q.paginate(page=1, per_page=3, error_out=False)
        print(f"✓ {r.total} órdenes totales")
        for o in r.items:
            print(
                f"  {o.numero}: {o.proveedor.nombre if o.proveedor else None} ({len(o.detalles)} detalles)"
            )
        print("✓ Query exitosa!")
    except Exception as e:
        import traceback

        print("ERROR:")
        traceback.print_exc()
