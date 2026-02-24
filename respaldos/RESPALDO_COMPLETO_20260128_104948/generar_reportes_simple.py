"""
Generador de 3 Reportes de Flujo de Inventario (VERSION SIMPLIFICADA)
======================================================================
Sin logs de SQLAlchemy para mejor legibilidad
"""

# Suprimir logs de SQLAlchemy
import logging

logging.getLogger("sqlalchemy").setLevel(logging.ERROR)
logging.getLogger("sqlalchemy.pool").setLevel(logging.ERROR)

from app import app, db
from src.models.inventario import Producto, Lote
from src.models.compras import OrdenCompra
from src.models.requisiciones import Requisicion, RequisicionDetalle
from src.models.usuarios import Usuario
from collections import defaultdict
from datetime import datetime
from decimal import Decimal

app.app_context().push()

print("\n" + "=" * 80)
print("AUDITORIA COMPLETA: FLUJO DE INVENTARIO INICIAL -> REQUISICIONES")
print("=" * 80)

# ===== REPORTE 1: INVENTARIO INICIAL =====
print("\n" + "-" * 80)
print("REPORTE 1: INVENTARIO INICIAL (OC-Inicial)")
print("-" * 80)

total_cantidad = 0
total_valor = Decimal("0.00")

oc_iniciales = OrdenCompra.query.filter(
    db.or_(
        OrdenCompra.numero.like("%Inicial%"),
        OrdenCompra.numero.like("%INICIAL%"),
        OrdenCompra.numero.like("%inicial%"),
        OrdenCompra.numero.like("OC-0000%"),
    )
).all()

if not oc_iniciales:
    oc_iniciales = (
        OrdenCompra.query.order_by(OrdenCompra.fecha_creacion.asc()).limit(1).all()
    )

print(f"\nOrdenes de Compra Iniciales encontradas: {len(oc_iniciales)}")

inventario_inicial_por_producto = defaultdict(
    lambda: {
        "producto_id": None,
        "sku": None,
        "nombre": None,
        "cantidad_inicial": 0,
        "costo_unitario": 0,
        "valor_total": Decimal("0.00"),
        "numero_oc": None,
        "fecha_oc": None,
        "lotes_iniciales": [],
    }
)

for oc in oc_iniciales:
    print(f"\n  OC: {oc.numero}")
    print(f"  Fecha: {oc.fecha_creacion}")
    print(f"  Proveedor: {oc.proveedor.nombre if oc.proveedor else 'N/A'}")

    lotes_oc = Lote.query.filter_by(orden_compra_id=oc.id).all()
    print(f"  Lotes asociados: {len(lotes_oc)}")

    for lote in lotes_oc:
        prod = lote.producto
        cant_inicial = float(lote.cantidad_inicial)
        costo = float(lote.costo_unitario)
        valor = cant_inicial * costo

        inventario_inicial_por_producto[prod.id]["producto_id"] = prod.id
        inventario_inicial_por_producto[prod.id]["sku"] = prod.sku
        inventario_inicial_por_producto[prod.id]["nombre"] = prod.nombre
        inventario_inicial_por_producto[prod.id]["cantidad_inicial"] += cant_inicial
        inventario_inicial_por_producto[prod.id]["costo_unitario"] = costo
        inventario_inicial_por_producto[prod.id]["valor_total"] += Decimal(str(valor))
        inventario_inicial_por_producto[prod.id]["numero_oc"] = oc.numero
        inventario_inicial_por_producto[prod.id]["fecha_oc"] = oc.fecha_creacion
        inventario_inicial_por_producto[prod.id]["lotes_iniciales"].append(
            {
                "codigo_lote": lote.codigo_lote,
                "cantidad": cant_inicial,
                "costo": costo,
                "valor": valor,
            }
        )

if inventario_inicial_por_producto:
    print(
        f'\n{"ID":<5} {"SKU":<12} {"PRODUCTO":<35} {"CANTIDAD":<12} {"COSTO U.":<10} {"VALOR TOTAL":<15}'
    )
    print("-" * 89)

    for prod_id in sorted(inventario_inicial_por_producto.keys()):
        info = inventario_inicial_por_producto[prod_id]
        cantidad = info["cantidad_inicial"]
        valor = info["valor_total"]

        print(
            f"{info['producto_id']:<5} {info['sku']:<12} {info['nombre'][:35]:<35} {cantidad:<12.2f} ${info['costo_unitario']:<9.2f} ${valor:<14.2f}"
        )

        total_cantidad += cantidad
        total_valor += valor

    print("-" * 89)
    print(f"{'TOTAL':<52} {total_cantidad:<12.2f} {'':<10} ${total_valor:<14.2f}")
    print(f"\nProductos iniciales: {len(inventario_inicial_por_producto)}")
    print(f"Cantidad total inicial: {total_cantidad:.2f}")
    print(f"Valor total inicial: ${total_valor:.2f}")
else:
    print("[!] No se encontro inventario inicial registrado")
    total_cantidad = 0
    total_valor = Decimal("0.00")

# ===== REPORTE 2: OC/FACTURA ACTUAL =====
print("\n\n" + "-" * 80)
print("REPORTE 2: OC/FACTURA ACTUAL (Todos los productos ingresados en lotes)")
print("-" * 80)

productos_ingresados = defaultdict(
    lambda: {
        "producto_id": None,
        "sku": None,
        "nombre": None,
        "cantidad_total_lotes": 0,
        "cantidad_disponible": 0,
        "costo_promedio": 0,
        "valor_total": Decimal("0.00"),
        "lotes_count": 0,
        "lotes_detalles": [],
    }
)

todos_lotes = Lote.query.all()

for lote in todos_lotes:
    prod = lote.producto
    cant_disp = float(lote.cantidad_disponible)
    cant_inicial = float(lote.cantidad_inicial)
    costo = float(lote.costo_unitario)
    valor = cant_inicial * costo

    productos_ingresados[prod.id]["producto_id"] = prod.id
    productos_ingresados[prod.id]["sku"] = prod.sku
    productos_ingresados[prod.id]["nombre"] = prod.nombre
    productos_ingresados[prod.id]["cantidad_total_lotes"] += cant_inicial
    productos_ingresados[prod.id]["cantidad_disponible"] += cant_disp
    productos_ingresados[prod.id]["lotes_count"] += 1
    productos_ingresados[prod.id]["valor_total"] += Decimal(str(valor))

    productos_ingresados[prod.id]["lotes_detalles"].append(
        {
            "codigo_lote": lote.codigo_lote,
            "cantidad_inicial": cant_inicial,
            "cantidad_disponible": cant_disp,
            "fecha_entrada": lote.fecha_entrada,
            "costo": costo,
            "consumido": cant_inicial - cant_disp,
        }
    )

print(
    f'\n{"ID":<5} {"SKU":<12} {"PRODUCTO":<30} {"LOTES":<7} {"CANT. INGR.":<12} {"CANT. DISP.":<12} {"CONSUMIDO":<12}'
)
print("-" * 90)

total_ingresado = 0
total_disponible = 0
total_consumido = 0

for prod_id in sorted(productos_ingresados.keys()):
    info = productos_ingresados[prod_id]
    ingresado = info["cantidad_total_lotes"]
    disponible = info["cantidad_disponible"]
    consumido = ingresado - disponible

    print(
        f"{info['producto_id']:<5} {info['sku']:<12} {info['nombre'][:30]:<30} {info['lotes_count']:<7} {ingresado:<12.2f} {disponible:<12.2f} {consumido:<12.2f}"
    )

    total_ingresado += ingresado
    total_disponible += disponible
    total_consumido += consumido

print("-" * 90)
print(
    f"{'TOTAL':<54} {'':<7} {total_ingresado:<12.2f} {total_disponible:<12.2f} {total_consumido:<12.2f}"
)
print(f"\nProductos ingresados: {len(productos_ingresados)}")
print(f"Cantidad total ingresada: {total_ingresado:.2f}")
print(f"Cantidad total disponible: {total_disponible:.2f}")
print(f"Cantidad total consumida: {total_consumido:.2f}")

# ===== REPORTE 3: REQUISICIONES ENTREGADAS =====
print("\n\n" + "-" * 80)
print("REPORTE 3: REQUISICIONES ENTREGADAS")
print("-" * 80)

productos_entregados = defaultdict(
    lambda: {
        "producto_id": None,
        "sku": None,
        "nombre": None,
        "cantidad_total_entregada": 0,
        "requisiciones_count": 0,
        "detalles": [],
    }
)

# Buscar requisiciones entregadas
requisiciones_entregadas = Requisicion.query.filter(
    Requisicion.estado.in_(["Entregada", "Completada", "ENTREGADA", "COMPLETADA"])
).all()

print(
    f"\nRequisiciones con estado Entregada/Completada: {len(requisiciones_entregadas)}"
)

for req in requisiciones_entregadas:
    for detalle in req.detalles:
        prod = detalle.producto
        cantidad = float(detalle.cantidad_solicitada)

        productos_entregados[prod.id]["producto_id"] = prod.id
        productos_entregados[prod.id]["sku"] = prod.sku
        productos_entregados[prod.id]["nombre"] = prod.nombre
        productos_entregados[prod.id]["cantidad_total_entregada"] += cantidad
        productos_entregados[prod.id]["requisiciones_count"] = len(
            set(
                [
                    d.requisicion_id
                    for d in RequisicionDetalle.query.filter_by(
                        producto_id=prod.id
                    ).all()
                ]
            )
        )
        productos_entregados[prod.id]["detalles"].append(
            {
                "requisicion_id": req.id,
                "cantidad": cantidad,
                "fecha": req.fecha_creacion,
            }
        )

print(
    f'\n{"ID":<5} {"SKU":<12} {"PRODUCTO":<30} {"CANT. ENTREGADA":<18} {"# REQUISICIONES":<15}'
)
print("-" * 82)

total_entregado = 0

for prod_id in sorted(productos_entregados.keys()):
    info = productos_entregados[prod_id]
    cantidad = info["cantidad_total_entregada"]

    print(
        f"{info['producto_id']:<5} {info['sku']:<12} {info['nombre'][:30]:<30} {cantidad:<18.2f} {info['requisiciones_count']:<15}"
    )

    total_entregado += cantidad

print("-" * 82)
print(f"{'TOTAL':<47} {total_entregado:<18.2f}")
print(f"\nProductos entregados: {len(productos_entregados)}")
print(f"Cantidad total entregada: {total_entregado:.2f}")

# ===== VERIFICACION DEL FLUJO =====
print("\n\n" + "=" * 80)
print("VERIFICACION DEL FLUJO: INVENTARIO INICIAL -> REQUISICIONES")
print("=" * 80)

print(f"\n[INFO] RESUMEN GENERAL:")
print(f"  Inventario Inicial:      {total_cantidad:.2f} unidades")
print(f"  OC/Factura Actual:       {total_ingresado:.2f} unidades")
print(f"  Requisiciones Entregadas: {total_entregado:.2f} unidades")
print(f"  Stock Disponible Actual:  {total_disponible:.2f} unidades")

print(f"\n[VALORES] Montos:")
print(f"  Valor Inventario Inicial:      ${total_valor:.2f}")
print(f"  Valor Requisiciones Entregadas: ${Decimal(str(total_entregado * 2.52)):.2f}")

# Validar balances
print(f"\n[OK] VALIDACION DE FLUJO:")

balance_entrada_salida = total_ingresado - total_entregado - total_disponible
if abs(balance_entrada_salida) < 0.01:
    print(f"  [OK] Balance correcto: Ingresado = Entregado + Disponible")
    print(f"    {total_ingresado:.2f} = {total_entregado:.2f} + {total_disponible:.2f}")
else:
    print(f"  [!] Discrepancia detectada:")
    print(f"    Ingresado: {total_ingresado:.2f}")
    print(f"    Entregado + Disponible: {total_entregado + total_disponible:.2f}")
    print(f"    Diferencia: {balance_entrada_salida:.2f}")

print("\n" + "=" * 80 + "\n")
print("[*] Script completado exitosamente")
print("[*] Se han generado 3 reportes completos")
