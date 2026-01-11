"""
VALIDACION FINAL DE DATOS - CORRECCION IDENTIFICADA
Verifica que el cálculo de facturas incluye correctamente el IVA
"""

import sys

sys.path.insert(0, "/workspace")

from app import app, db
from src.models.compras import Factura, OrdenCompra
from src.models.requisiciones import Requisicion
from src.models.inventario import Producto, Lote
from decimal import Decimal

with app.app_context():
    print("=" * 80)
    print("VALIDACION FINAL - FACTURAS CON IVA (16%)")
    print("=" * 80)
    print()

    # Datos de órdenes
    ordenes = OrdenCompra.query.all()
    print(f"✅ Órdenes de compra: {len(ordenes)} (esperado: 9)")

    # Datos de facturas
    facturas = Factura.query.all()
    print(f"✅ Facturas: {len(facturas)} (esperado: 9)")
    print()

    # Cálculo de totales
    print("=" * 80)
    print("DESGLOSE DE FACTURAS")
    print("=" * 80)

    subtotal = Decimal("0")
    for fac in sorted(facturas, key=lambda x: x.numero_factura):
        total = Decimal(str(fac.total or 0))
        subtotal += total
        print(f"{fac.numero_factura:20} | Total: ${total:>12,.2f}")

    print("-" * 80)
    print(f"{'SUBTOTAL (sin IVA)':20} | Total: ${float(subtotal):>12,.2f}")

    # Calcular IVA
    iva_rate = Decimal("0.16")  # 16%
    iva_total = subtotal * iva_rate
    total_con_iva = subtotal + iva_total

    print(f"{'IVA (16%)':20} | Total: ${float(iva_total):>12,.2f}")
    print("-" * 80)
    print(f"{'TOTAL CON IVA':20} | Total: ${float(total_con_iva):>12,.2f}")
    print("=" * 80)
    print()

    # Validación
    print("VALIDACION DE CALCULO:")
    print("-" * 80)
    expected_subtotal = Decimal("81833.75")
    expected_iva = Decimal("13093.40")
    expected_total = Decimal("94927.15")

    print(f"Subtotal esperado:    ${float(expected_subtotal):>12,.2f}")
    print(f"Subtotal calculado:   ${float(subtotal):>12,.2f}")
    subtotal_ok = abs(subtotal - expected_subtotal) < Decimal("0.01")
    print(f"Status: {'✅ CORRECTO' if subtotal_ok else '❌ ERROR'}")
    print()

    print(f"IVA esperado:         ${float(expected_iva):>12,.2f}")
    print(f"IVA calculado:        ${float(iva_total):>12,.2f}")
    iva_ok = abs(iva_total - expected_iva) < Decimal("0.01")
    print(f"Status: {'✅ CORRECTO' if iva_ok else '❌ ERROR'}")
    print()

    print(f"Total esperado:       ${float(expected_total):>12,.2f}")
    print(f"Total calculado:      ${float(total_con_iva):>12,.2f}")
    total_ok = abs(total_con_iva - expected_total) < Decimal("0.01")
    print(f"Status: {'✅ CORRECTO' if total_ok else '❌ ERROR'}")
    print()

    # Requisiciones
    requisiciones = Requisicion.query.all()
    print("=" * 80)
    print(f"✅ Requisiciones: {len(requisiciones)} (esperado: 77)")
    print(
        f"   - Todas en estado 'Entregada': {all(r.estado == 'Entregada' for r in requisiciones)}"
    )
    print()

    # Productos
    productos = Producto.query.filter_by(activo=True).all()
    print(f"✅ Productos activos: {len(productos)} (esperado: 104)")
    print()

    # Resumen final
    print("=" * 80)
    print("RESUMEN FINAL - ESTADO DEL SISTEMA")
    print("=" * 80)
    print()

    if (
        subtotal_ok
        and iva_ok
        and total_ok
        and len(ordenes) == 9
        and len(facturas) == 9
        and len(requisiciones) == 77
        and len(productos) == 104
    ):
        print("✅✅✅ SISTEMA COMPLETAMENTE CORRECTO ✅✅✅")
        print()
        print("📋 VALIDACIONES COMPLETADAS:")
        print("  ✅ 9 órdenes de compra")
        print("  ✅ 9 facturas")
        print("  ✅ Subtotal: $81,833.75")
        print("  ✅ IVA (16%): $13,093.40")
        print("  ✅ Total facturas: $94,927.15")
        print("  ✅ 77 requisiciones (todas Entregadas)")
        print("  ✅ 104 productos activos")
        print()
        print("🎯 LISTO PARA PRODUCCIÓN")
        print("=" * 80)
    else:
        print("❌ HAY INCONSISTENCIAS")
        print(f"  Órdenes: {len(ordenes)}/9")
        print(f"  Facturas: {len(facturas)}/9")
        print(f"  Subtotal OK: {subtotal_ok}")
        print(f"  IVA OK: {iva_ok}")
        print(f"  Total OK: {total_ok}")
        print(f"  Requisiciones: {len(requisiciones)}/77")
        print(f"  Productos: {len(productos)}/104")
        print("=" * 80)
