#!/usr/bin/env python3
"""Verificar estado de datos del sistema 2025"""

from src.models import Usuario, Producto, Requisicion, OrdenCompra, Factura, Proveedor
from app import app
import logging

# Silenciar logs
logging.getLogger("sqlalchemy").setLevel(logging.CRITICAL)
logging.getLogger("werkzeug").setLevel(logging.CRITICAL)

with app.app_context():
    usuarios = Usuario.query.all()
    productos = Producto.query.all()
    ocs = OrdenCompra.query.all()
    requisiciones = Requisicion.query.all()
    facturas = Factura.query.all()
    proveedores = Proveedor.query.all()

    print("\n" + "=" * 60)
    print("  DIAGNÓSTICO: ESTADO DE DATOS DEL SISTEMA - AÑO 2025")
    print("=" * 60)

    print(f"\n📊 CONTEOS ACTUALES vs. ESPERADOS:")
    print(
        f'  👥 USUARIOS:          {len(usuarios):3d} / 15  {"✓" if len(usuarios) == 15 else "✗"}'
    )
    print(
        f'  📦 PRODUCTOS:         {len(productos):3d} / 104 {"✓" if len(productos) == 104 else "✗"}'
    )
    print(
        f'  📋 ÓRDENES COMPRA:    {len(ocs):3d} / 10  {"✓" if len(ocs) == 10 else "✗"}'
    )
    print(
        f'  📝 REQUISICIONES:     {len(requisiciones):3d} / 84  {"✓" if len(requisiciones) == 84 else "✗"}'
    )
    print(f"  🧾 FACTURAS:          {len(facturas):3d}")
    print(f"  🏢 PROVEEDORES:       {len(proveedores):3d}")

    # Verificar OC inicial
    oc_inicial = next((oc for oc in ocs if "inicial" in oc.numero.lower()), None)
    print(f"\n🔍 VERIFICACIÓN FIFO:")
    print(f'  OC-INICIAL/FAC-INICIAL: {"✓ EXISTE" if oc_inicial else "✗ NO EXISTE"}')
    if oc_inicial:
        print(f"    - Número: {oc_inicial.numero}")
        print(f"    - Estado: {oc_inicial.estado}")

    # Estado de OCs
    print(f"\n📋 ESTADO DE ÓRDENES DE COMPRA:")
    oc_estados = {}
    for oc in ocs:
        estado = oc.estado
        oc_estados[estado] = oc_estados.get(estado, 0) + 1
    for estado, count in sorted(oc_estados.items()):
        print(f"    - {estado}: {count}")

    # Primeras líneas de datos
    print(f"\n📍 MUESTRA DE DATOS:")
    print(f"  Primeros 3 USUARIOS:")
    for u in usuarios[:3]:
        print(
            f'    - {u.username}: {u.nombre} ({u.rol_obj.nombre if u.rol_obj else "sin rol"})'
        )

    print(f"  Primeros 3 PRODUCTOS:")
    for p in productos[:3]:
        print(f"    - {p.nombre} (SKU: {p.sku}, Stock: {p.stock_actual})")

    print(f"  Primeros 3 ÓRDENES DE COMPRA:")
    for oc in ocs[:3]:
        print(
            f'    - {oc.numero}: {oc.proveedor_obj.nombre if oc.proveedor_obj else "sin proveedor"} ({oc.fecha_creacion})'
        )

    print("\n" + "=" * 60)
    print("  DATOS LISTOS PARA CARGAR DESDE FUENTE EXTERNA")
    print("=" * 60 + "\n")
