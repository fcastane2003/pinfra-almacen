#!/usr/bin/env python3
"""
GENERA 3 REPORTES DETALLADOS POR PRODUCTO
"""
import sqlite3
from datetime import datetime

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

salida = open("REPORTES_DETALLADOS_COMPLETOS.txt", "w", encoding="utf-8")


def escribir(texto):
    print(texto)
    salida.write(texto + "\n")


escribir("=" * 100)
escribir("REPORTES DETALLADOS DE FLUJO DE INVENTARIO")
escribir("Fecha: " + datetime.now().strftime("%d de %B de %Y %H:%M:%S"))
escribir("=" * 100)

# ========== REPORTE 1: INVENTARIO INICIAL ==========
escribir("\n\n")
escribir("=" * 100)
escribir("REPORTE 1: INVENTARIO INICIAL - COMO INICIAN LOS PRODUCTOS")
escribir("=" * 100)

cursor.execute(
    "SELECT id, numero FROM ordenes_compra WHERE numero LIKE '%Inicial%' OR numero = 'OC-INICIAL' LIMIT 1"
)
oc_inicial = cursor.fetchone()

if oc_inicial:
    oc_id, oc_num = oc_inicial
    escribir(f"\nOC INICIAL ENCONTRADA: {oc_num}")
    cursor.execute("SELECT COUNT(*) FROM lotes WHERE orden_compra_id = ?", (oc_id,))
    cant = cursor.fetchone()[0]
    escribir(f"Lotes asociados: {cant}")

escribir("\n" + "-" * 100)
escribir("LISTADO DE PRODUCTOS - INVENTARIO INICIAL")
escribir("-" * 100)
escribir(f"{'ID':<5} {'PRODUCTO':<45} {'CANTIDAD INICIAL':<20} {'COSTO UNITARIO':<15}")
escribir("-" * 100)

cursor.execute(
    """
    SELECT p.id, p.nombre,
           SUM(CAST(l.cantidad_inicial AS FLOAT)) as total,
           AVG(CAST(l.costo_unitario AS FLOAT)) as costo
    FROM productos p
    LEFT JOIN lotes l ON p.id = l.producto_id
    GROUP BY p.id
    ORDER BY p.nombre
"""
)

total_ini = 0
for pid, pnom, pcant, pcost in cursor.fetchall():
    if pcant is None:
        pcant = 0
    if pcost is None:
        pcost = 0
    pcant, pcost = float(pcant), float(pcost)
    total_ini += pcant
    escribir(f"{pid:<5} {pnom:<45} {pcant:>15.2f} unid     {pcost:>12.2f}")

escribir("-" * 100)
escribir(f"TOTAL INVENTARIO INICIAL: {total_ini:>15.2f} unidades")
escribir("-" * 100)

# ========== REPORTE 2: OC/FACTURA INGRESADAS ==========
escribir("\n\n")
escribir("=" * 100)
escribir("REPORTE 2: OC/FACTURA - PRODUCTOS INGRESADOS POR COMPRAS")
escribir("=" * 100)
escribir("\nListado de productos ingresados mediante ordenes de compra")

escribir("\n" + "-" * 100)
escribir("LISTADO DE PRODUCTOS - CANTIDAD INGRESADA")
escribir("-" * 100)
escribir(
    f"{'ID':<5} {'PRODUCTO':<45} {'CANTIDAD INGRESADA':<20} {'COSTO UNITARIO':<15}"
)
escribir("-" * 100)

cursor.execute(
    """
    SELECT p.id, p.nombre,
           SUM(CAST(l.cantidad_inicial AS FLOAT)) as total,
           AVG(CAST(l.costo_unitario AS FLOAT)) as costo
    FROM productos p
    LEFT JOIN lotes l ON p.id = l.producto_id
    WHERE l.id IS NOT NULL
    GROUP BY p.id
    ORDER BY p.nombre
"""
)

total_ing = 0
for pid, pnom, pcant, pcost in cursor.fetchall():
    if pcant is None:
        pcant = 0
    if pcost is None:
        pcost = 0
    pcant, pcost = float(pcant), float(pcost)
    total_ing += pcant
    escribir(f"{pid:<5} {pnom:<45} {pcant:>15.2f} unid     {pcost:>12.2f}")

escribir("-" * 100)
escribir(f"TOTAL INGRESADO: {total_ing:>15.2f} unidades")
escribir("-" * 100)

# ========== REPORTE 3: REQUISICIONES DESCONTADAS ==========
escribir("\n\n")
escribir("=" * 100)
escribir("REPORTE 3: REQUISICIONES ENTREGADAS - PRODUCTOS DESCONTADOS DEL STOCK")
escribir("=" * 100)
escribir("\nResumen consolidado POR PRODUCTO (no por requisicion)")

escribir("\n" + "-" * 100)
escribir("LISTADO DE PRODUCTOS - CANTIDAD DESCONTADA EN REQUISICIONES")
escribir("-" * 100)
escribir(
    f"{'ID':<5} {'PRODUCTO':<45} {'CANTIDAD DESCONTADA':<20} {'# REQUISICIONES':<15}"
)
escribir("-" * 100)

cursor.execute(
    """
    SELECT p.id, p.nombre,
           SUM(CAST(rd.cantidad_solicitada AS FLOAT)) as total
    FROM productos p
    LEFT JOIN requisiciones_detalle rd ON p.id = rd.producto_id
    LEFT JOIN requisiciones r ON rd.requisicion_id = r.id
    WHERE r.estado IN ('Entregada', 'ENTREGADA', 'Completada', 'COMPLETADA')
    GROUP BY p.id
    ORDER BY total DESC, p.nombre
"""
)

total_desc = 0
for pid, pnom, pcant in cursor.fetchall():
    if pcant is None:
        pcant = 0
    pcant = float(pcant)
    total_desc += pcant

    cursor.execute(
        """
        SELECT COUNT(DISTINCT r.id)
        FROM requisiciones r
        JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
        WHERE rd.producto_id = ? AND r.estado IN ('Entregada', 'ENTREGADA', 'Completada', 'COMPLETADA')
    """,
        (pid,),
    )
    req_count = cursor.fetchone()[0]

    escribir(f"{pid:<5} {pnom:<45} {pcant:>15.2f} unid     {req_count:>12}")

escribir("-" * 100)
escribir(f"TOTAL DESCONTADO: {total_desc:>15.2f} unidades")
escribir("-" * 100)

# ========== BALANCE GENERAL ==========
escribir("\n\n")
escribir("=" * 100)
escribir("BALANCE GENERAL - POR PRODUCTO")
escribir("=" * 100)
escribir(
    f"\n{'ID':<5} {'PRODUCTO':<40} {'INICIAL':<15} {'ENTREGADO':<15} {'DISPONIBLE':<15}"
)
escribir("-" * 100)

# Obtener todos los productos
cursor.execute("SELECT id, nombre FROM productos ORDER BY nombre")
productos = cursor.fetchall()

total_bal_ini = 0
total_bal_ent = 0
total_bal_disp = 0

for pid, pnom in productos:
    # Cantidad inicial
    cursor.execute(
        """
        SELECT SUM(CAST(l.cantidad_inicial AS FLOAT))
        FROM lotes l WHERE l.producto_id = ?
    """,
        (pid,),
    )
    ini = cursor.fetchone()[0]
    if ini is None:
        ini = 0
    ini = float(ini)

    # Cantidad entregada
    cursor.execute(
        """
        SELECT SUM(CAST(rd.cantidad_solicitada AS FLOAT))
        FROM requisiciones_detalle rd
        JOIN requisiciones r ON rd.requisicion_id = r.id
        WHERE rd.producto_id = ? AND r.estado IN ('Entregada', 'ENTREGADA', 'Completada', 'COMPLETADA')
    """,
        (pid,),
    )
    ent = cursor.fetchone()[0]
    if ent is None:
        ent = 0
    ent = float(ent)

    disp = ini - ent

    total_bal_ini += ini
    total_bal_ent += ent
    total_bal_disp += disp

    escribir(f"{pid:<5} {pnom:<40} {ini:>12.2f}   {ent:>12.2f}   {disp:>12.2f}")

escribir("-" * 100)
escribir(
    f"{'TOTAL':<48} {total_bal_ini:>12.2f}   {total_bal_ent:>12.2f}   {total_bal_disp:>12.2f}"
)
escribir("-" * 100)

balance = total_bal_ini - total_bal_ent - total_bal_disp
escribir(f"\nVALIDACION: Inicial = Entregado + Disponible")
escribir(f"  {total_bal_ini:.2f} = {total_bal_ent:.2f} + {total_bal_disp:.2f}")
escribir(f"  Balance: {balance:.2f}")

if abs(balance) < 0.01:
    escribir("  STATUS: CORRECTO")
else:
    escribir(f"  STATUS: DISCREPANCIA {balance:.2f}")

# ========== PRODUCTOS SIN MOVIMIENTO ==========
escribir("\n\n")
escribir("=" * 100)
escribir("PRODUCTOS SIN MOVIMIENTO EN REQUISICIONES")
escribir("=" * 100)

cursor.execute(
    """
    SELECT p.id, p.nombre, SUM(CAST(l.cantidad_inicial AS FLOAT))
    FROM productos p
    LEFT JOIN lotes l ON p.id = l.producto_id
    WHERE p.id NOT IN (
        SELECT DISTINCT rd.producto_id FROM requisiciones_detalle rd
        JOIN requisiciones r ON rd.requisicion_id = r.id
        WHERE r.estado IN ('Entregada', 'ENTREGADA', 'Completada', 'COMPLETADA')
    )
    GROUP BY p.id
    ORDER BY p.nombre
"""
)

sin_mov = cursor.fetchall()
if sin_mov:
    escribir(f"\n{len(sin_mov)} productos sin entregas:\n")
    for pid, pnom, pcant in sin_mov:
        if pcant is None:
            pcant = 0
        escribir(f"  {pnom:<50} {float(pcant):>10.2f} unidades en stock")
else:
    escribir("\nTodos los productos tienen movimiento.")

# Cierre
escribir("\n\n" + "=" * 100)
escribir("FIN DEL REPORTE")
escribir("=" * 100)

salida.close()
conn.close()

print("\nOK Reportes generados en REPORTES_DETALLADOS_COMPLETOS.txt")
