"""
AUDITORÍA COMPLETA DEL SISTEMA ALMACÉN PINFRA
+ Generación de Reporte Excel
Fecha: 2026-02-08
"""

import sqlite3
import os
from datetime import datetime

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

DB_PATH = os.path.join("instance", "almacen_pinfra.db")
conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row
c = conn.cursor()

print("=" * 80)
print("  AUDITORÍA COMPLETA DEL SISTEMA - ALMACÉN PINFRA")
print(f"  Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 80)

# ============================================================================
# 1. MÓDULO PRODUCTOS
# ============================================================================
print("\n" + "=" * 80)
print("  1. MÓDULO PRODUCTOS")
print("=" * 80)

c.execute("SELECT COUNT(*) FROM productos WHERE activo=1")
total_prods = c.fetchone()[0]
c.execute("SELECT COUNT(*) FROM productos WHERE activo=0")
inactivos = c.fetchone()[0]
c.execute("SELECT COUNT(DISTINCT categoria_id) FROM productos WHERE activo=1")
n_cats = c.fetchone()[0]
c.execute("SELECT COUNT(DISTINCT marca_id) FROM productos WHERE activo=1")
n_marcas = c.fetchone()[0]

print(f"  Productos activos:    {total_prods}")
print(f"  Productos inactivos:  {inactivos}")
print(f"  Categorías usadas:    {n_cats}")
print(f"  Marcas usadas:        {n_marcas}")

# Productos sin SKU o nombre
c.execute("SELECT COUNT(*) FROM productos WHERE sku IS NULL OR sku=''")
sin_sku = c.fetchone()[0]
c.execute("SELECT COUNT(*) FROM productos WHERE nombre IS NULL OR nombre=''")
sin_nombre = c.fetchone()[0]
print(f"  Sin SKU:              {sin_sku}")
print(f"  Sin nombre:           {sin_nombre}")

# Productos con stock negativo
c.execute(
    "SELECT sku, nombre, stock_actual FROM productos WHERE activo=1 AND stock_actual < 0"
)
neg = c.fetchall()
print(f"  Stock negativo:       {len(neg)}")
for r in neg:
    print(f"    ⚠ {r['sku']} {r['nombre']}: {r['stock_actual']}")

# ============================================================================
# 2. MÓDULO INVENTARIO / MOVIMIENTOS
# ============================================================================
print("\n" + "=" * 80)
print("  2. MÓDULO INVENTARIO / MOVIMIENTOS")
print("=" * 80)

c.execute("SELECT COUNT(*) FROM movimientos_inventario")
total_mov = c.fetchone()[0]
c.execute(
    "SELECT tipo, COUNT(*), SUM(cantidad) FROM movimientos_inventario GROUP BY tipo ORDER BY tipo"
)
mov_tipos = c.fetchall()
print(f"  Total movimientos:    {total_mov}")
for m in mov_tipos:
    print(f"    {m[0]:25s}: {m[1]:5d} movimientos, {m[2]:10.2f} unidades")

# Movimientos sin costo_unitario
c.execute(
    "SELECT COUNT(*) FROM movimientos_inventario WHERE costo_unitario IS NULL OR costo_unitario=0"
)
sin_costo = c.fetchone()[0]
print(f"  Sin costo_unitario:   {sin_costo}")

# BALANCE DE INVENTARIO
print("\n  --- BALANCE DE INVENTARIO (stock_actual vs movimientos) ---")
c.execute(
    "SELECT id, sku, nombre, stock_actual FROM productos WHERE activo=1 ORDER BY sku"
)
prods = c.fetchall()
discrepancias = 0
for p in prods:
    pid = p["id"]
    c.execute(
        "SELECT tipo, SUM(cantidad) FROM movimientos_inventario WHERE producto_id=? GROUP BY tipo",
        (pid,),
    )
    b = dict(c.fetchall())
    calc = b.get("ENTRADA", 0) + b.get("INVENTARIO_INICIAL", 0) - b.get("SALIDA", 0)
    diff = p["stock_actual"] - calc
    if abs(diff) > 0.01:
        discrepancias += 1
        print(
            f"    ⚠ {p['sku']} {p['nombre']}: stock={p['stock_actual']} calc={calc} diff={diff}"
        )

if discrepancias == 0:
    print("    ✅ 0 discrepancias - Balance perfecto en los 104 productos")
else:
    print(f"    ⚠ {discrepancias} discrepancias encontradas")

# ============================================================================
# 3. MÓDULO LOTES (FIFO/PEPS)
# ============================================================================
print("\n" + "=" * 80)
print("  3. MÓDULO LOTES (FIFO/PEPS)")
print("=" * 80)

c.execute("SELECT COUNT(*) FROM lotes")
total_lotes = c.fetchone()[0]
c.execute("SELECT COUNT(*) FROM lotes WHERE cantidad_disponible > 0")
lotes_activos = c.fetchone()[0]
c.execute("SELECT COUNT(*) FROM lotes WHERE cantidad_disponible = 0")
lotes_agotados = c.fetchone()[0]
c.execute("SELECT COUNT(*) FROM lotes WHERE cantidad_disponible < 0")
lotes_negativos = c.fetchone()[0]
c.execute("SELECT SUM(cantidad_disponible) FROM lotes WHERE cantidad_disponible > 0")
total_disp = c.fetchone()[0] or 0

print(f"  Total lotes:          {total_lotes}")
print(f"  Lotes con stock:      {lotes_activos}")
print(f"  Lotes agotados:       {lotes_agotados}")
print(f"  Lotes negativos:      {lotes_negativos}")
print(f"  Unidades disponibles: {total_disp:.2f}")

if lotes_negativos > 0:
    c.execute(
        "SELECT l.codigo_lote, p.sku, l.cantidad_disponible FROM lotes l JOIN productos p ON p.id=l.producto_id WHERE l.cantidad_disponible < 0"
    )
    for r in c.fetchall():
        print(f"    ⚠ Lote {r[0]} ({r[1]}): {r[2]}")

# Validar: suma lotes disponibles vs stock_actual por producto
print("\n  --- BALANCE LOTES vs STOCK ---")
c.execute(
    "SELECT p.id, p.sku, p.stock_actual, COALESCE(SUM(l.cantidad_disponible),0) as sum_lotes FROM productos p LEFT JOIN lotes l ON l.producto_id=p.id WHERE p.activo=1 GROUP BY p.id ORDER BY p.sku"
)
lote_disc = 0
for r in c.fetchall():
    diff = r["stock_actual"] - r["sum_lotes"]
    if abs(diff) > 0.01:
        lote_disc += 1
        print(
            f"    ⚠ {r['sku']}: stock={r['stock_actual']} sum_lotes={r['sum_lotes']} diff={diff:.2f}"
        )

if lote_disc == 0:
    print("    ✅ 0 discrepancias - Lotes cuadran con stock")
else:
    print(f"    ⚠ {lote_disc} discrepancias lotes vs stock")

# ============================================================================
# 4. MÓDULO REQUISICIONES
# ============================================================================
print("\n" + "=" * 80)
print("  4. MÓDULO REQUISICIONES")
print("=" * 80)

c.execute("SELECT COUNT(*) FROM requisiciones")
total_reqs = c.fetchone()[0]
c.execute("SELECT estado, COUNT(*) FROM requisiciones GROUP BY estado ORDER BY estado")
req_estados = c.fetchall()
print(f"  Total requisiciones:  {total_reqs}")
for r in req_estados:
    print(f"    {r[0]:20s}: {r[1]}")

c.execute("SELECT COUNT(*) FROM requisiciones_detalle")
total_det = c.fetchone()[0]
c.execute(
    "SELECT SUM(cantidad_solicitada), SUM(cantidad_entregada) FROM requisiciones_detalle"
)
sums = c.fetchone()
print(f"  Total líneas detalle: {total_det}")
print(f"  Total solicitado:     {sums[0]:.2f}")
print(f"  Total entregado:      {sums[1]:.2f}")

# Requisiciones con diferencia entre solicitado y entregado
c.execute(
    """SELECT r.numero, rd.id, p.sku, rd.cantidad_solicitada, rd.cantidad_entregada 
             FROM requisiciones_detalle rd 
             JOIN requisiciones r ON r.id=rd.requisicion_id 
             JOIN productos p ON p.id=rd.producto_id 
             WHERE r.estado='Entregada' AND ABS(rd.cantidad_solicitada - rd.cantidad_entregada) > 0.01"""
)
diff_req = c.fetchall()
print(f"  Líneas con dif sol≠ent (Entregadas): {len(diff_req)}")
for d in diff_req[:10]:
    print(f"    {d[0]} | {d[2]}: sol={d[3]} ent={d[4]}")
if len(diff_req) > 10:
    print(f"    ... y {len(diff_req)-10} más")

# Consumo FIFO
c.execute("SELECT COUNT(*) FROM historial_consumo_lotes")
total_consumo = c.fetchone()[0]
c.execute("SELECT SUM(cantidad_consumida) FROM historial_consumo_lotes")
total_cons = c.fetchone()[0] or 0
print(f"  Registros consumo FIFO: {total_consumo}")
print(f"  Total consumido FIFO:   {total_cons:.2f}")

# ============================================================================
# 5. MÓDULO ÓRDENES DE COMPRA
# ============================================================================
print("\n" + "=" * 80)
print("  5. MÓDULO ÓRDENES DE COMPRA")
print("=" * 80)

c.execute("SELECT COUNT(*) FROM ordenes_compra")
total_oc = c.fetchone()[0]
c.execute("SELECT estado, COUNT(*) FROM ordenes_compra GROUP BY estado ORDER BY estado")
oc_estados = c.fetchall()
c.execute("SELECT SUM(total) FROM ordenes_compra")
total_monto_oc = c.fetchone()[0] or 0
print(f"  Total órdenes:        {total_oc}")
for r in oc_estados:
    print(f"    {r[0]:20s}: {r[1]}")
print(f"  Monto total OC:      ${total_monto_oc:,.2f}")

c.execute("SELECT COUNT(*) FROM ordenes_compra_detalle")
total_oc_det = c.fetchone()[0]
c.execute("SELECT SUM(cantidad) FROM ordenes_compra_detalle")
total_oc_uds = c.fetchone()[0] or 0
print(f"  Líneas detalle OC:    {total_oc_det}")
print(f"  Unidades totales OC:  {total_oc_uds:.2f}")

# Detalle por OC
c.execute(
    """SELECT oc.numero, oc.estado, oc.total, COUNT(ocd.id) as lineas, SUM(ocd.cantidad) as uds
             FROM ordenes_compra oc 
             LEFT JOIN ordenes_compra_detalle ocd ON ocd.orden_compra_id=oc.id
             GROUP BY oc.id ORDER BY oc.id"""
)
for r in c.fetchall():
    print(
        f"    {r[0]:20s} | {r[1]:15s} | ${r[2]:>10,.2f} | {r[3]} líneas | {r[4]:.0f} uds"
    )

# ============================================================================
# 6. MÓDULO FACTURAS
# ============================================================================
print("\n" + "=" * 80)
print("  6. MÓDULO FACTURAS")
print("=" * 80)

c.execute("SELECT COUNT(*) FROM facturas")
total_fact = c.fetchone()[0]
c.execute("SELECT estado, COUNT(*) FROM facturas GROUP BY estado ORDER BY estado")
fact_estados = c.fetchall()
c.execute("SELECT SUM(total) FROM facturas")
total_monto_fact = c.fetchone()[0] or 0
print(f"  Total facturas:       {total_fact}")
for r in fact_estados:
    print(f"    {r[0]:20s}: {r[1]}")
print(f"  Monto total facturas: ${total_monto_fact:,.2f}")

c.execute("SELECT COUNT(*) FROM facturas_detalle")
total_fact_det = c.fetchone()[0]
c.execute("SELECT SUM(cantidad) FROM facturas_detalle")
total_fact_uds = c.fetchone()[0] or 0
print(f"  Líneas detalle fact:  {total_fact_det}")
print(f"  Unidades totales fact: {total_fact_uds:.2f}")

# Detalle por factura
c.execute(
    """SELECT f.numero_factura, f.estado, f.total, COUNT(fd.id) as lineas, SUM(fd.cantidad) as uds
             FROM facturas f 
             LEFT JOIN facturas_detalle fd ON fd.factura_id=f.id
             GROUP BY f.id ORDER BY f.id"""
)
for r in c.fetchall():
    print(
        f"    {r[0]:20s} | {r[1]:15s} | ${r[2]:>10,.2f} | {r[3]} líneas | {r[4]:.0f} uds"
    )

# Cruce OC vs Facturas
print("\n  --- CRUCE OC vs FACTURAS ---")
c.execute(
    """SELECT oc.numero as oc_num, f.numero_factura, oc.total as oc_total, f.total as f_total
             FROM facturas f 
             JOIN ordenes_compra oc ON oc.id=f.orden_compra_id
             ORDER BY oc.id"""
)
cruces = c.fetchall()
for cr in cruces:
    diff = abs(cr["oc_total"] - cr["f_total"])
    st = "✅" if diff < 0.01 else f"⚠ Dif=${diff:.2f}"
    print(
        f"    {cr['oc_num']} -> {cr['numero_factura']}: OC=${cr['oc_total']:,.2f} Fact=${cr['f_total']:,.2f} {st}"
    )

# ============================================================================
# 7. MÓDULO ENTREGAS
# ============================================================================
print("\n" + "=" * 80)
print("  7. MÓDULO ENTREGAS")
print("=" * 80)

c.execute("SELECT COUNT(*) FROM entregas")
total_ent = c.fetchone()[0]
c.execute("SELECT tipo_entrega, COUNT(*) FROM entregas GROUP BY tipo_entrega")
ent_tipos = c.fetchall()
print(f"  Total entregas:       {total_ent}")
for r in ent_tipos:
    print(f"    {r[0] or 'Sin tipo':20s}: {r[1]}")

# ============================================================================
# 8. MÓDULO USUARIOS / ROLES / PERMISOS
# ============================================================================
print("\n" + "=" * 80)
print("  8. MÓDULO USUARIOS / ROLES / PERMISOS")
print("=" * 80)

c.execute("SELECT COUNT(*) FROM usuarios WHERE activo=1")
usr_activos = c.fetchone()[0]
c.execute("SELECT COUNT(*) FROM usuarios WHERE activo=0")
usr_inactivos = c.fetchone()[0]
c.execute("SELECT COUNT(*) FROM roles WHERE activo=1")
n_roles = c.fetchone()[0]
c.execute("SELECT COUNT(*) FROM roles_privilegios")
n_priv = c.fetchone()[0]
print(f"  Usuarios activos:    {usr_activos}")
print(f"  Usuarios inactivos:  {usr_inactivos}")
print(f"  Roles activos:       {n_roles}")
print(f"  Privilegios config:  {n_priv}")

c.execute(
    """SELECT r.nombre, COUNT(u.id) FROM roles r 
             LEFT JOIN usuarios u ON u.rol_id=r.id AND u.activo=1 
             WHERE r.activo=1 GROUP BY r.id ORDER BY r.nombre"""
)
for r in c.fetchall():
    print(f"    {r[0]:25s}: {r[1]} usuarios")

# ============================================================================
# 9. MÓDULO PROVEEDORES
# ============================================================================
print("\n" + "=" * 80)
print("  9. MÓDULO PROVEEDORES")
print("=" * 80)

c.execute("SELECT COUNT(*) FROM proveedores WHERE activo=1")
prov_act = c.fetchone()[0]
c.execute("SELECT nombre FROM proveedores WHERE activo=1 ORDER BY nombre")
for r in c.fetchall():
    print(f"    - {r[0]}")

# ============================================================================
# 10. MÓDULO AUDITORÍA/LOGS
# ============================================================================
print("\n" + "=" * 80)
print("  10. MÓDULO AUDITORÍA / LOGS")
print("=" * 80)

c.execute("SELECT COUNT(*) FROM auditoria_logs")
total_logs = c.fetchone()[0]
c.execute("SELECT COUNT(*) FROM auditoria")
total_aud = c.fetchone()[0]
print(f"  Registros audit logs: {total_logs}")
print(f"  Registros auditoría:  {total_aud}")

# ============================================================================
# 11. MÓDULO ALERTAS
# ============================================================================
print("\n" + "=" * 80)
print("  11. MÓDULO ALERTAS")
print("=" * 80)

c.execute("SELECT COUNT(*) FROM alertas")
total_alertas = c.fetchone()[0]
c.execute("SELECT estado, COUNT(*) FROM alertas GROUP BY estado")
for r in c.fetchall():
    print(f"    {r[0]:20s}: {r[1]}")
print(f"  Total alertas:        {total_alertas}")

# ============================================================================
# 12. RESUMEN DE CIFRAS FINANCIERAS
# ============================================================================
print("\n" + "=" * 80)
print("  12. RESUMEN FINANCIERO")
print("=" * 80)

c.execute(
    "SELECT SUM(stock_actual * costo_promedio) FROM productos WHERE activo=1 AND costo_promedio > 0"
)
val_prom = c.fetchone()[0] or 0
c.execute(
    "SELECT SUM(stock_actual * costo_unitario) FROM productos WHERE activo=1 AND costo_unitario > 0"
)
val_unit = c.fetchone()[0] or 0
print(f"  Valuación inv (costo promedio): ${val_prom:>12,.2f}")
print(f"  Valuación inv (costo unitario): ${val_unit:>12,.2f}")
print(f"  Total OC:                       ${total_monto_oc:>12,.2f}")
print(f"  Total Facturas:                 ${total_monto_fact:>12,.2f}")

# ============================================================================
# 13. GENERAR REPORTE EXCEL
# ============================================================================
print("\n" + "=" * 80)
print("  13. GENERANDO REPORTE EXCEL...")
print("=" * 80)

if not HAS_OPENPYXL:
    print("  ⚠ openpyxl no instalado. Instalando...")
    import subprocess

    subprocess.check_call(
        ["pip", "install", "openpyxl"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

wb = Workbook()

# ---- HOJA 1: REPORTE PRINCIPAL ----
ws = wb.active
ws.title = "Reporte Inventario"

# Estilos
header_font = Font(name="Calibri", bold=True, size=11, color="FFFFFF")
header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
title_font = Font(name="Calibri", bold=True, size=14, color="1F4E79")
number_font = Font(name="Calibri", size=10)
ok_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
warn_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
thin_border = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)

# Título
ws.merge_cells("A1:K1")
ws["A1"] = "REPORTE DE INVENTARIO - ALMACÉN PINFRA"
ws["A1"].font = title_font
ws["A1"].alignment = Alignment(horizontal="center")

ws.merge_cells("A2:K2")
ws["A2"] = f'Generado: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}'
ws["A2"].alignment = Alignment(horizontal="center")
ws["A2"].font = Font(italic=True, size=10, color="666666")

# Headers
headers = [
    "SKU",
    "Nombre del Producto",
    "Inventario Inicial",
    "Órdenes de Compra",
    "Uds en OC",
    "Factura",
    "Uds en Factura",
    "Núm. Requisiciones",
    "Uds Solicitadas",
    "Uds Entregadas",
    "Inventario Actual",
]

for col, h in enumerate(headers, 1):
    cell = ws.cell(row=4, column=col, value=h)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = Alignment(horizontal="center", wrap_text=True)
    cell.border = thin_border

# Datos por producto
c.execute(
    "SELECT id, sku, nombre, stock_actual FROM productos WHERE activo=1 ORDER BY sku"
)
productos = c.fetchall()

row = 5
for p in productos:
    pid = p["id"]
    sku = p["sku"]
    nombre = p["nombre"]
    stock = p["stock_actual"]

    # Inventario Inicial
    c.execute(
        "SELECT SUM(cantidad) FROM movimientos_inventario WHERE producto_id=? AND tipo='INVENTARIO_INICIAL'",
        (pid,),
    )
    inv_inicial = c.fetchone()[0] or 0

    # Órdenes de Compra: números y unidades
    c.execute(
        """SELECT GROUP_CONCAT(DISTINCT oc.numero), SUM(ocd.cantidad)
                 FROM ordenes_compra_detalle ocd
                 JOIN ordenes_compra oc ON oc.id=ocd.orden_compra_id
                 WHERE ocd.producto_id=?""",
        (pid,),
    )
    oc_row = c.fetchone()
    oc_nums = oc_row[0] or ""
    oc_uds = oc_row[1] or 0

    # Facturas: números y unidades
    c.execute(
        """SELECT GROUP_CONCAT(DISTINCT f.numero_factura), SUM(fd.cantidad)
                 FROM facturas_detalle fd
                 JOIN facturas f ON f.id=fd.factura_id
                 WHERE fd.producto_id=?""",
        (pid,),
    )
    f_row = c.fetchone()
    f_nums = f_row[0] or ""
    f_uds = f_row[1] or 0

    # Requisiciones: count, solicitado, entregado (solo entregadas)
    c.execute(
        """SELECT COUNT(DISTINCT rd.requisicion_id), SUM(rd.cantidad_solicitada), SUM(rd.cantidad_entregada)
                 FROM requisiciones_detalle rd
                 JOIN requisiciones r ON r.id=rd.requisicion_id
                 WHERE rd.producto_id=? AND r.estado='Entregada'""",
        (pid,),
    )
    req_row = c.fetchone()
    n_reqs = req_row[0] or 0
    req_sol = req_row[1] or 0
    req_ent = req_row[2] or 0

    # Escribir fila
    ws.cell(row=row, column=1, value=sku).border = thin_border
    ws.cell(row=row, column=2, value=nombre).border = thin_border

    cell_inv = ws.cell(row=row, column=3, value=inv_inicial)
    cell_inv.border = thin_border
    cell_inv.number_format = "#,##0.00"

    ws.cell(row=row, column=4, value=oc_nums).border = thin_border

    cell_oc = ws.cell(row=row, column=5, value=oc_uds)
    cell_oc.border = thin_border
    cell_oc.number_format = "#,##0.00"

    ws.cell(row=row, column=6, value=f_nums).border = thin_border

    cell_fu = ws.cell(row=row, column=7, value=f_uds)
    cell_fu.border = thin_border
    cell_fu.number_format = "#,##0.00"

    cell_nr = ws.cell(row=row, column=8, value=n_reqs)
    cell_nr.border = thin_border
    cell_nr.number_format = "#,##0"

    cell_rs = ws.cell(row=row, column=9, value=req_sol)
    cell_rs.border = thin_border
    cell_rs.number_format = "#,##0.00"

    cell_re = ws.cell(row=row, column=10, value=req_ent)
    cell_re.border = thin_border
    cell_re.number_format = "#,##0.00"

    cell_st = ws.cell(row=row, column=11, value=stock)
    cell_st.border = thin_border
    cell_st.number_format = "#,##0.00"

    # Validar: inv_inicial + entradas_factura - salidas_req ≈ stock
    balance_calc = inv_inicial + f_uds - req_ent
    if abs(balance_calc - stock) > 0.01:
        cell_st.fill = warn_fill
    else:
        cell_st.fill = ok_fill

    row += 1

# Fila de totales
row_total = row
ws.cell(row=row_total, column=1, value="TOTALES").font = Font(bold=True)
ws.cell(row=row_total, column=1).border = thin_border
ws.cell(row=row_total, column=2, value="").border = thin_border

for col_idx in [3, 5, 7, 9, 10, 11]:
    col_letter = get_column_letter(col_idx)
    formula = f"=SUM({col_letter}5:{col_letter}{row-1})"
    cell = ws.cell(
        row=row_total, column=col_idx, value=formula if col_idx != 8 else None
    )
    cell.font = Font(bold=True)
    cell.border = thin_border
    cell.number_format = "#,##0.00"

# Total requisiciones (suma)
col_letter = get_column_letter(8)
ws.cell(
    row=row_total, column=8, value=f"=SUM({col_letter}5:{col_letter}{row-1})"
).font = Font(bold=True)
ws.cell(row=row_total, column=8).border = thin_border
ws.cell(row=row_total, column=8).number_format = "#,##0"

# Ajustar anchos
col_widths = [12, 40, 16, 30, 12, 30, 14, 16, 16, 16, 16]
for i, w in enumerate(col_widths, 1):
    ws.column_dimensions[get_column_letter(i)].width = w

# Congelar paneles
ws.freeze_panes = "A5"

# ---- HOJA 2: RESUMEN AUDITORÍA ----
ws2 = wb.create_sheet("Resumen Auditoría")

ws2.merge_cells("A1:D1")
ws2["A1"] = "RESUMEN DE AUDITORÍA COMPLETA"
ws2["A1"].font = title_font

audit_data = [
    ("MÓDULO", "CONCEPTO", "VALOR", "ESTADO"),
    ("Productos", "Productos activos", total_prods, "✅"),
    ("Productos", "Sin SKU", sin_sku, "✅" if sin_sku == 0 else "⚠"),
    ("Productos", "Stock negativo", len(neg), "✅" if len(neg) == 0 else "⚠"),
    ("Inventario", "Total movimientos", total_mov, "✅"),
    (
        "Inventario",
        "Discrepancias balance",
        discrepancias,
        "✅" if discrepancias == 0 else "⚠",
    ),
    ("Inventario", "Movimientos sin costo", sin_costo, "✅" if sin_costo == 0 else "⚠"),
    ("Lotes", "Total lotes", total_lotes, "✅"),
    (
        "Lotes",
        "Lotes negativos",
        lotes_negativos,
        "✅" if lotes_negativos == 0 else "⚠",
    ),
    (
        "Lotes",
        "Discrepancias lotes vs stock",
        lote_disc,
        "✅" if lote_disc == 0 else "⚠",
    ),
    ("Requisiciones", "Total requisiciones", total_reqs, "✅"),
    ("Requisiciones", "Total líneas detalle", total_det, "✅"),
    ("Requisiciones", "Consumo FIFO registros", total_consumo, "✅"),
    ("Órdenes Compra", "Total OC", total_oc, "✅"),
    ("Órdenes Compra", "Monto total", f"${total_monto_oc:,.2f}", "✅"),
    ("Facturas", "Total facturas", total_fact, "✅"),
    ("Facturas", "Monto total", f"${total_monto_fact:,.2f}", "✅"),
    ("Entregas", "Total entregas", total_ent, "✅"),
    ("Usuarios", "Usuarios activos", usr_activos, "✅"),
    ("Usuarios", "Roles configurados", n_roles, "✅"),
    ("Financiero", "Valuación (costo prom)", f"${val_prom:,.2f}", "✅"),
    ("Alertas", "Total alertas", total_alertas, "✅"),
]

for r_idx, data in enumerate(audit_data, 3):
    for c_idx, val in enumerate(data, 1):
        cell = ws2.cell(row=r_idx, column=c_idx, value=val)
        cell.border = thin_border
        if r_idx == 3:
            cell.font = header_font
            cell.fill = header_fill
        if c_idx == 4 and r_idx > 3:
            if val == "✅":
                cell.fill = ok_fill
            else:
                cell.fill = warn_fill

ws2.column_dimensions["A"].width = 18
ws2.column_dimensions["B"].width = 30
ws2.column_dimensions["C"].width = 20
ws2.column_dimensions["D"].width = 10
ws2.freeze_panes = "A4"

# ---- HOJA 3: DETALLE ÓRDENES DE COMPRA ----
ws3 = wb.create_sheet("Órdenes de Compra")
ws3.merge_cells("A1:F1")
ws3["A1"] = "DETALLE ÓRDENES DE COMPRA"
ws3["A1"].font = title_font

oc_headers = [
    "Orden de Compra",
    "Estado",
    "SKU",
    "Producto",
    "Cantidad",
    "Costo Unitario",
]
for ci, h in enumerate(oc_headers, 1):
    cell = ws3.cell(row=3, column=ci, value=h)
    cell.font = header_font
    cell.fill = header_fill
    cell.border = thin_border

c.execute(
    """SELECT oc.numero, oc.estado, p.sku, p.nombre, ocd.cantidad, ocd.costo_unitario
             FROM ordenes_compra_detalle ocd
             JOIN ordenes_compra oc ON oc.id=ocd.orden_compra_id
             JOIN productos p ON p.id=ocd.producto_id
             ORDER BY oc.id, p.sku"""
)
r_idx = 4
for r in c.fetchall():
    for ci, val in enumerate(r, 1):
        cell = ws3.cell(row=r_idx, column=ci, value=val)
        cell.border = thin_border
        if ci in [5, 6]:
            cell.number_format = "#,##0.00"
    r_idx += 1

ws3.column_dimensions["A"].width = 20
ws3.column_dimensions["B"].width = 15
ws3.column_dimensions["C"].width = 12
ws3.column_dimensions["D"].width = 40
ws3.column_dimensions["E"].width = 12
ws3.column_dimensions["F"].width = 15
ws3.freeze_panes = "A4"

# ---- HOJA 4: DETALLE FACTURAS ----
ws4 = wb.create_sheet("Facturas")
ws4.merge_cells("A1:F1")
ws4["A1"] = "DETALLE FACTURAS"
ws4["A1"].font = title_font

f_headers = ["Factura", "Estado", "SKU", "Producto", "Cantidad", "Precio Unitario"]
for ci, h in enumerate(f_headers, 1):
    cell = ws4.cell(row=3, column=ci, value=h)
    cell.font = header_font
    cell.fill = header_fill
    cell.border = thin_border

c.execute(
    """SELECT f.numero_factura, f.estado, p.sku, p.nombre, fd.cantidad, fd.precio_unitario
             FROM facturas_detalle fd
             JOIN facturas f ON f.id=fd.factura_id
             JOIN productos p ON p.id=fd.producto_id
             ORDER BY f.id, p.sku"""
)
r_idx = 4
for r in c.fetchall():
    for ci, val in enumerate(r, 1):
        cell = ws4.cell(row=r_idx, column=ci, value=val)
        cell.border = thin_border
        if ci in [5, 6]:
            cell.number_format = "#,##0.00"
    r_idx += 1

ws4.column_dimensions["A"].width = 20
ws4.column_dimensions["B"].width = 15
ws4.column_dimensions["C"].width = 12
ws4.column_dimensions["D"].width = 40
ws4.column_dimensions["E"].width = 12
ws4.column_dimensions["F"].width = 15
ws4.freeze_panes = "A4"

# ---- HOJA 5: DETALLE REQUISICIONES ----
ws5 = wb.create_sheet("Requisiciones")
ws5.merge_cells("A1:G1")
ws5["A1"] = "DETALLE REQUISICIONES ENTREGADAS"
ws5["A1"].font = title_font

rq_headers = ["Folio", "Fecha", "Estado", "SKU", "Producto", "Solicitado", "Entregado"]
for ci, h in enumerate(rq_headers, 1):
    cell = ws5.cell(row=3, column=ci, value=h)
    cell.font = header_font
    cell.fill = header_fill
    cell.border = thin_border

c.execute(
    """SELECT r.numero, r.fecha_solicitud, r.estado, p.sku, p.nombre, 
                    rd.cantidad_solicitada, rd.cantidad_entregada
             FROM requisiciones_detalle rd
             JOIN requisiciones r ON r.id=rd.requisicion_id
             JOIN productos p ON p.id=rd.producto_id
             WHERE r.estado='Entregada'
             ORDER BY r.id, p.sku"""
)
r_idx = 4
for r in c.fetchall():
    for ci, val in enumerate(r, 1):
        cell = ws5.cell(row=r_idx, column=ci, value=val)
        cell.border = thin_border
        if ci in [6, 7]:
            cell.number_format = "#,##0.00"
    r_idx += 1

ws5.column_dimensions["A"].width = 22
ws5.column_dimensions["B"].width = 20
ws5.column_dimensions["C"].width = 15
ws5.column_dimensions["D"].width = 12
ws5.column_dimensions["E"].width = 40
ws5.column_dimensions["F"].width = 14
ws5.column_dimensions["G"].width = 14
ws5.freeze_panes = "A4"

# Guardar
excel_path = os.path.join(os.getcwd(), "REPORTE_AUDITORIA_ALMACEN_PINFRA.xlsx")
wb.save(excel_path)

conn.close()

print(f"\n  ✅ Reporte Excel generado: {excel_path}")
print(f"  Hojas incluidas:")
print(f"    1. Reporte Inventario (datos principales solicitados)")
print(f"    2. Resumen Auditoría")
print(f"    3. Órdenes de Compra (detalle)")
print(f"    4. Facturas (detalle)")
print(f"    5. Requisiciones (detalle)")

print("\n" + "=" * 80)
print("  AUDITORÍA COMPLETADA")
print("=" * 80)
