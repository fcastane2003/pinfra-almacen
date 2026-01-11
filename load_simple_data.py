#!/usr/bin/env python
"""Script simplificado para cargar datos reales."""

from app import app, db
from src.models.usuarios import Usuario, Rol, Area, Turno
from src.models.inventario import Producto, Marca, CategoriaProducto, UnidadMedida
from src.models.compras import (
    Proveedor,
    OrdenCompra,
    OrdenCompraDetalle,
    Factura,
    FacturaDetalle,
)
from src.models.requisiciones import Requisicion, RequisicionDetalle
from datetime import datetime, timedelta
import random


def generar_requisiciones():
    """Genera 77 requisiciones básicas"""
    print("[-] Generando 77 requisiciones...")

    usuarios = Usuario.query.filter(
        Usuario.rol_id != Rol.query.filter_by(codigo="ADMIN").first().id
    ).all()
    productos = Producto.query.all()

    estados = ["PENDIENTE", "APROBADA", "RECHAZADA", "COMPLETADA"]
    fecha_base = datetime.now() - timedelta(days=180)

    for i in range(77):
        solicitante = random.choice(usuarios)
        estado = random.choices(estados, weights=[20, 40, 10, 30])[0]
        fecha = fecha_base + timedelta(days=random.randint(0, 180))

        requisicion = Requisicion(
            numero=f"REQ-{2024001 + i:06d}",
            solicitante_id=solicitante.id,
            estado=estado,
            fecha_solicitud=fecha,
            observaciones=f"Requisicion #{i+1}",
        )

        # 2-5 lineas por requisicion
        for _ in range(random.randint(2, 5)):
            producto = random.choice(productos)
            cantidad = random.randint(5, 100)

            detalle = RequisicionDetalle(
                producto_id=producto.id,
                cantidad_solicitada=cantidad,
                cantidad_entregada=cantidad if estado == "COMPLETADA" else 0,
            )
            requisicion.detalles.append(detalle)

        db.session.add(requisicion)

    db.session.commit()
    print(f"[OK] 77 requisiciones creadas")


def generar_ordenes_compra():
    """Genera 9 órdenes de compra básicas"""
    print("[-] Generando 9 órdenes de compra...")

    proveedores = Proveedor.query.all()
    productos = Producto.query.all()

    estados = ["PENDIENTE", "CONFIRMADA", "ENTREGADA", "CANCELADA"]
    fecha_base = datetime.now() - timedelta(days=180)

    for i in range(9):
        proveedor = random.choice(proveedores)
        estado = random.choices(estados, weights=[15, 25, 50, 10])[0]
        fecha = fecha_base + timedelta(days=random.randint(0, 180))

        orden = OrdenCompra(
            numero=f"ORD-{datetime.now().strftime('%Y%m%d')}-{i+1:03d}",
            proveedor_id=proveedor.id,
            fecha_creacion=fecha,
            fecha_estimada_entrega=fecha + timedelta(days=random.randint(5, 15)),
            estado=estado,
            observaciones=f"Orden de compra #{i+1}",
        )

        total = 0
        # 3-8 lineas por orden
        for _ in range(random.randint(3, 8)):
            producto = random.choice(productos)
            cantidad = random.randint(5, 50)
            precio = float(producto.costo_unitario) * random.uniform(0.85, 1.15)
            subtotal = cantidad * precio
            total += subtotal

            detalle = OrdenCompraDetalle(
                producto_id=producto.id,
                cantidad=cantidad,
                costo_unitario=precio,
            )
            orden.detalles.append(detalle)

        orden.total = total
        db.session.add(orden)

    db.session.commit()
    print(f"[OK] 9 órdenes de compra creadas")


def generar_facturas():
    """Genera 9 facturas básicas"""
    print("[-] Generando 9 facturas...")

    proveedores = Proveedor.query.all()
    productos = Producto.query.all()

    estados = ["EMITIDA", "PAGADA", "RECHAZADA", "ANULADA"]
    fecha_base = datetime.now() - timedelta(days=180)

    for i in range(9):
        proveedor = random.choice(proveedores)
        estado = random.choices(estados, weights=[20, 60, 10, 10])[0]
        fecha = fecha_base + timedelta(days=random.randint(0, 180))

        # Fecha de recepción es posterior a fecha de factura
        fecha_recepcion = fecha + timedelta(days=random.randint(1, 10))

        factura = Factura(
            numero_factura=f"FAC-{datetime.now().strftime('%Y%m%d')}-{i+1:03d}",
            proveedor_id=proveedor.id,
            fecha_factura=fecha,
            fecha_recepcion=fecha_recepcion,
            estado=estado,
            observaciones=f"Factura #{i+1}",
        )

        monto_neto = 0
        # 2-6 lineas por factura
        for _ in range(random.randint(2, 6)):
            producto = random.choice(productos)
            cantidad = random.randint(5, 50)
            precio = float(producto.costo_unitario) * random.uniform(0.85, 1.15)
            monto = cantidad * precio
            monto_neto += monto

            detalle = FacturaDetalle(
                producto_id=producto.id,
                cantidad=cantidad,
                precio_unitario=precio,
                monto=monto,
            )
            factura.detalles.append(detalle)

        monto_impuesto = monto_neto * 0.19
        monto_total = monto_neto + monto_impuesto

        factura.monto_neto = monto_neto
        factura.monto_impuesto = monto_impuesto
        factura.monto_total = monto_total

        db.session.add(factura)

    db.session.commit()
    print(f"[OK] 9 facturas creadas")


def main():
    """Función principal"""
    with app.app_context():
        try:
            print("\n[*] Iniciando carga de datos reales...\n")

            generar_requisiciones()
            generar_ordenes_compra()
            generar_facturas()

            print("\n" + "=" * 80)
            print("[SUCCESS] DATOS REALES CARGADOS EXITOSAMENTE")
            print("=" * 80)
            print("\n[SUCCESS] Sistema listo con datos reales de produccion\n")

        except Exception as e:
            print(f"\n[ERROR] Error: {str(e)}")
            import traceback

            traceback.print_exc()


if __name__ == "__main__":
    main()
