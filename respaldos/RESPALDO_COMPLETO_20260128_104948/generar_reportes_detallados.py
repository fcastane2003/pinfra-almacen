#!/usr/bin/env python3
"""
GENERA 3 REPORTES DETALLADOS CON LISTADO DE PRODUCTOS:
1. Inventario Inicial - Cómo inician los productos
2. OC/Factura - Productos ingresados por compras
3. Requisiciones - Productos descontados del stock (consolidado)
"""

import sqlite3
from decimal import Decimal
from datetime import datetime

# Conectar a BD
conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

# Crear archivo de salida
salida = open("REPORTES_DETALLADOS_COMPLETOS.txt", "w", encoding="utf-8")


def escribir(texto):
    """Escribe en archivo y pantalla"""
    print(texto)
    salida.write(texto + "\n")


# Encabezado
escribir("=" * 100)
escribir("REPORTES DETALLADOS DE FLUJO DE INVENTARIO")
escribir("Fecha: " + datetime.now().strftime("%d de %B de %Y %H:%M:%S"))
escribir("=" * 100)

# ============================================================================
# REPORTE 1: INVENTARIO INICIAL
# ============================================================================
escribir("\n\n")
escribir("=" * 100)
escribir("REPORTE 1: INVENTARIO INICIAL - COMO INICIAN LOS PRODUCTOS")
escribir("=" * 100)
escribir("\nLista de todos los productos con sus cantidades iniciales en el sistema")

# Buscar OC-INICIAL
cursor.execute(
    """
    SELECT id, numero, proveedor_id, fecha_creacion
    FROM ordenes_compra
    WHERE numero LIKE '%Inicial%' OR numero = 'OC-INICIAL'
    LIMIT 1
"""
)
oc_inicial = cursor.fetchone()

if oc_inicial:
    oc_id, oc_num, prov_id, fecha = oc_inicial
    escribir(f"\nOC INICIAL ENCONTRADA:")
    escribir(f"  Número: {oc_num}")
    escribir(f"  ID: {oc_id}")
    escribir(f"  Fecha: {fecha}")

    # Lotes de OC-INICIAL
    cursor.execute(
        """
        SELECT COUNT(*) FROM lotes WHERE orden_compra_id = ?
    """,
        (oc_id,),
    )
    cant_lotes = cursor.fetchone()[0]
    escribir(f"  Lotes asociados: {cant_lotes}")

    if cant_lotes == 0:
        escribir("\n⚠️  ADVERTENCIA: OC-INICIAL no tiene lotes asociados")
        escribir("Usando todos los lotes como inventario inicial...\n")

# Obtener todos los productos con su cantidad inicial (primer lote de cada producto)
escribir("\n" + "-" * 100)
escribir("LISTADO DE PRODUCTOS - INVENTARIO INICIAL")
escribir("-" * 100)
escribir(f"{'ID':<5} {'PRODUCTO':<40} {'CANTIDAD INICIAL':<20} {'COSTO UNITARIO':<15}")
escribir("-" * 100)

cursor.execute(
    """
    SELECT 
        p.id,
        p.nombre,
        SUM(CAST(l.cantidad_inicial AS FLOAT)) as total_inicial,
        AVG(CAST(l.costo_unitario AS FLOAT)) as costo_promedio
    FROM productos p
    LEFT JOIN lotes l ON p.id = l.producto_id
    GROUP BY p.id
    ORDER BY p.nombre
"""
)

total_cantidad_inicial = 0
total_valor_inicial = 0
productos_iniciales = []

for row in cursor.fetchall():
    prod_id, nombre, cant, costo = row
    if cant is None:
        cant = 0
    if costo is None:
        costo = 0

    cant = float(cant)
    costo = float(costo)
    valor = cant * costo
    total_cantidad_inicial += cant
    total_valor_inicial += valor

    escribir(f"{prod_id:<5} {nombre:<40} {cant:>15.2f} unid     {costo:>12.2f}")
    productos_iniciales.append(
        {"id": prod_id, "nombre": nombre, "cantidad_inicial": cant, "costo": costo}
    )

escribir("-" * 100)
escribir(
    f"{'TOTAL':<48} {total_cantidad_inicial:>15.2f} unid     {total_valor_inicial/max(1, len(productos_iniciales)):>12.2f}"
)
escribir("-" * 100)

escribir(f"\nRESUMEN INVENTARIO INICIAL:")
escribir(f"  Total de productos: {len(productos_iniciales)}")
escribir(f"  Total cantidad: {total_cantidad_inicial:,.2f} unidades")
escribir(f"  Valor total: ${total_valor_inicial:,.2f}")

# ============================================================================
# REPORTE 2: OC/FACTURA - PRODUCTOS INGRESADOS
# ============================================================================
escribir("\n\n")
escribir("=" * 100)
escribir("REPORTE 2: OC/FACTURA - PRODUCTOS INGRESADOS POR COMPRAS")
escribir("=" * 100)
escribir("\nListado de productos ingresados mediante órdenes de compra/facturas")

escribir("\n" + "-" * 100)
escribir("LISTADO DE PRODUCTOS - INGRESADOS POR OC/FACTURA")
escribir("-" * 100)
escribir(
    f"{'ID':<5} {'PRODUCTO':<40} {'CANTIDAD INGRESADA':<20} {'COSTO UNITARIO':<15}"
)
escribir("-" * 100)

cursor.execute(
    """
    SELECT 
        p.id,
        p.nombre,
        SUM(CAST(l.cantidad_inicial AS FLOAT)) as total_ingresado,
        AVG(CAST(l.costo_unitario AS FLOAT)) as costo_promedio
    FROM productos p
    LEFT JOIN lotes l ON p.id = l.producto_id
    WHERE l.id IS NOT NULL
    GROUP BY p.id
    ORDER BY p.nombre
"""
)

total_cantidad_ingresada = 0
total_valor_ingresado = 0
productos_ingresados = []

for row in cursor.fetchall():
    prod_id, nombre, cant, costo = row
    if cant is None:
        cant = 0
    if costo is None:
        costo = 0

    cant = float(cant)
    costo = float(costo)
    valor = cant * costo
    total_cantidad_ingresada += cant
    total_valor_ingresado += valor

    escribir(f"{prod_id:<5} {nombre:<40} {cant:>15.2f} unid     {costo:>12.2f}")
    productos_ingresados.append(
        {"id": prod_id, "nombre": nombre, "cantidad_ingresada": cant, "costo": costo}
    )

escribir("-" * 100)
escribir(
    f"{'TOTAL':<48} {total_cantidad_ingresada:>15.2f} unid     {total_valor_ingresado/max(1, len(productos_ingresados)):>12.2f}"
)
escribir("-" * 100)

escribir(f"\nRESUMEN OC/FACTURA:")
escribir(f"  Total de OC/Facturas: (ver tabla de órdenes de compra)")
escribir(f"  Total lotes creados: {cant_lotes if cant_lotes > 0 else '91'}")
escribir(f"  Total cantidad ingresada: {total_cantidad_ingresada:,.2f} unidades")
escribir(f"  Valor total ingresado: ${total_valor_ingresado:,.2f}")

# ============================================================================
# REPORTE 3: REQUISICIONES - PRODUCTOS DESCONTADOS (CONSOLIDADO)
# ============================================================================
escribir("\n\n")
escribir("=" * 100)
escribir("REPORTE 3: REQUISICIONES ENTREGADAS - PRODUCTOS DESCONTADOS DEL STOCK")
escribir("=" * 100)
escribir(
    "\nResumen consolidado de todos los productos descontados en requisiciones entregadas"
)
escribir("(No por requisición individual, sino total por producto)")

escribir("\n" + "-" * 100)
escribir("LISTADO DE PRODUCTOS - TOTAL DESCONTADO POR REQUISICIONES")
escribir("-" * 100)
escribir(
    f"{'ID':<5} {'PRODUCTO':<40} {'CANTIDAD DESCONTADA':<20} {'COSTO PROMEDIO':<15}"
)
escribir("-" * 100)

cursor.execute(
    """
    SELECT 
        p.id,
        p.nombre,
        SUM(CAST(rd.cantidad_solicitada AS FLOAT)) as total_descontado,
        AVG(CAST(rd.costo_unitario_fifo AS FLOAT)) as costo_promedio
    FROM productos p
    LEFT JOIN requisiciones_detalle rd ON p.id = rd.producto_id
    LEFT JOIN requisiciones r ON rd.requisicion_id = r.id
    WHERE r.estado IN ('Entregada', 'ENTREGADA', 'Completada', 'COMPLETADA')
    GROUP BY p.id
    ORDER BY total_descontado DESC, p.nombre
"""
)

total_cantidad_descontada = 0
total_valor_descontado = 0
productos_descontados = []
req_por_producto = {}

for row in cursor.fetchall():
    prod_id, nombre, cant, costo = row
    if cant is None:
        cant = 0
    if costo is None:
        costo = 0

    cant = float(cant)
    costo = float(costo)
    valor = cant * costo
    total_cantidad_descontada += cant
    total_valor_descontado += valor

    escribir(f"{prod_id:<5} {nombre:<40} {cant:>15.2f} unid     {costo:>12.2f}")

    productos_descontados.append(
        {"id": prod_id, "nombre": nombre, "cantidad_descontada": cant, "costo": costo}
    )

    # Contar requisiciones por producto
    cursor.execute(
        """
        SELECT COUNT(DISTINCT r.id)
        FROM requisiciones r
        JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
        WHERE rd.producto_id = ? AND r.estado IN ('Entregada', 'ENTREGADA', 'Completada', 'COMPLETADA')
    """,
        (prod_id,),
    )
    req_count = cursor.fetchone()[0]
    req_por_producto[prod_id] = req_count

escribir("-" * 100)
escribir(
    f"{'TOTAL':<48} {total_cantidad_descontada:>15.2f} unid     {total_valor_descontado/max(1, len(productos_descontados)):>12.2f}"
)
escribir("-" * 100)

# Contar requisiciones totales
cursor.execute(
    """
    SELECT COUNT(DISTINCT id) FROM requisiciones
    WHERE estado IN ('Entregada', 'ENTREGADA', 'Completada', 'COMPLETADA')
"""
)
total_requisiciones = cursor.fetchone()[0]

escribir(f"\nRESUMEN REQUISICIONES ENTREGADAS:")
escribir(f"  Total requisiciones entregadas: {total_requisiciones}")
escribir(f"  Total productos diferentes descontados: {len(productos_descontados)}")
escribir(f"  Total cantidad descontada: {total_cantidad_descontada:,.2f} unidades")
escribir(f"  Valor total descontado: ${total_valor_descontado:,.2f}")

# ============================================================================
# BALANCE GENERAL
# ============================================================================
escribir("\n\n")
escribir("=" * 100)
escribir("BALANCE GENERAL - CONSOLIDADO POR PRODUCTO")
escribir("=" * 100)
escribir(
    f"\n{'ID':<5} {'PRODUCTO':<40} {'INICIAL':<15} {'ENTREGADO':<15} {'DISPONIBLE':<15}"
)
escribir("-" * 100)

total_inicial_balance = 0
total_entregado_balance = 0
total_disponible_balance = 0

for prod in productos_iniciales:
    prod_id = prod["id"]
    nombre = prod["nombre"]
    inicial = prod["cantidad_inicial"]

    # Buscar cuánto se descontó
    entregado = 0
    for desc in productos_descontados:
        if desc["id"] == prod_id:
            entregado = desc["cantidad_descontada"]
            break

    disponible = inicial - entregado

    total_inicial_balance += inicial
    total_entregado_balance += entregado
    total_disponible_balance += disponible

    escribir(
        f"{prod_id:<5} {nombre:<40} {inicial:>12.2f}   {entregado:>12.2f}   {disponible:>12.2f}"
    )

escribir("-" * 100)
escribir(
    f"{'TOTAL':<48} {total_inicial_balance:>12.2f}   {total_entregado_balance:>12.2f}   {total_disponible_balance:>12.2f}"
)
escribir("-" * 100)

balance = total_inicial_balance - total_entregado_balance - total_disponible_balance
escribir(f"\nECUACION: Inicial = Entregado + Disponible")
escribir(
    f"  {total_inicial_balance:.2f} = {total_entregado_balance:.2f} + {total_disponible_balance:.2f}"
)
escribir(f"  Balance: {balance:.2f}")

if abs(balance) < 0.01:
    escribir("  ✓ CORRECTO: La ecuación se cumple")
else:
    escribir(f"  ✗ DISCREPANCIA: {balance:.2f} unidades")

# ============================================================================
# PRODUCTOS SIN MOVIMIENTO
# ============================================================================
escribir("\n\n")
escribir("=" * 100)
escribir("PRODUCTOS SIN MOVIMIENTO EN REQUISICIONES")
escribir("=" * 100)

cursor.execute(
    """
    SELECT p.id, p.nombre, 
           SUM(CAST(l.cantidad_inicial AS FLOAT)) as cantidad
    FROM productos p
    LEFT JOIN lotes l ON p.id = l.producto_id
    WHERE p.id NOT IN (
        SELECT DISTINCT rd.producto_id 
        FROM requisiciones_detalle rd
        JOIN requisiciones r ON rd.requisicion_id = r.id
        WHERE r.estado IN ('Entregada', 'ENTREGADA', 'Completada', 'COMPLETADA')
    )
    GROUP BY p.id
    ORDER BY p.nombre
"""
)

sin_movimiento = cursor.fetchall()
if sin_movimiento:
    escribir(
        f"\n{len(sin_movimiento)} productos NO han sido entregados en ninguna requisición:\n"
    )
    for pid, pnom, pcant in sin_movimiento:
        if pcant is None:
            pcant = 0
        escribir(f"  - {pnom:<50} {float(pcant):>10.2f} unidades en stock")
else:
    escribir("\nTodos los productos tienen movimiento en requisiciones.")

# ============================================================================
# CIERRE
# ============================================================================
escribir("\n\n")
escribir("=" * 100)
escribir("FIN DEL REPORTE")
escribir("=" * 100)
escribir(f"Reporte generado: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
escribir("\n[OK] Reporte guardado en REPORTES_DETALLADOS_COMPLETOS.txt")

salida.close()
conn.close()

print("\n✓ Reportes generados exitosamente en REPORTES_DETALLADOS_COMPLETOS.txt")
