import sqlite3
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font

productos = [
    ("PROD-030", "Fibra Negra"),
    ("PROD-031", "Fibra Verde"),
    ("PROD-058", "Micro Fibra Amarilla"),
    ("PROD-060", "Micro Fibra Azul"),
    ("PROD-061", "Micro Fibra Blanca"),
    ("PROD-062", "Micro Fibra Gris"),
    ("PROD-063", "Micro Fibra Verde"),
]

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("Auditoría semanal de requisiciones entregadas por producto:")
print("=" * 90)
for sku, nombre in productos:
    cursor.execute("SELECT id FROM productos WHERE sku=?", (sku,))
    prod = cursor.fetchone()
    if not prod:
        print(f"{sku} ({nombre}): No encontrado en base de datos.")
        print("-" * 90)
        continue
    pid = prod[0]
    cursor.execute(
        """
        SELECT r.fecha_entrega, rd.cantidad_entregada
        FROM requisiciones_detalle rd
        JOIN requisiciones r ON r.id=rd.requisicion_id
        WHERE rd.producto_id=? AND r.estado='Entregada' AND r.fecha_entrega IS NOT NULL
        ORDER BY r.fecha_entrega
    """,
        (pid,),
    )
    entregas = cursor.fetchall()
    if not entregas:
        print(f"SKU: {sku} | {nombre}: No hay entregas registradas.")
        print("-" * 90)
        continue
    semanas = {}
    for fecha, cantidad in entregas:
        # Soporta formato 'YYYY-MM-DD' o 'YYYY-MM-DD HH:MM:SS'
        try:
            dt = datetime.strptime(fecha, "%Y-%m-%d")
        except ValueError:
            dt = datetime.strptime(fecha.split()[0], "%Y-%m-%d")
        semana = dt.isocalendar()[1]
        año = dt.year
        key = f"{año}-W{semana:02d}"
        semanas.setdefault(key, 0)
        semanas[key] += cantidad
    print(f"SKU: {sku} | {nombre}")
    for sem, total in sorted(semanas.items()):
        print(f"  Semana {sem}: {total} unidades entregadas")
    print("-" * 90)

wb = Workbook()
ws = wb.active
ws.title = "Entregas Semanales"
header_font = Font(bold=True)
ws.append(["SKU", "Nombre", "Semana", "Unidades Entregadas"])
for cell in ws[1]:
    cell.font = header_font

for sku, nombre in productos:
    cursor.execute("SELECT id FROM productos WHERE sku=?", (sku,))
    prod = cursor.fetchone()
    if not prod:
        continue
    pid = prod[0]
    cursor.execute(
        """
        SELECT r.fecha_entrega, rd.cantidad_entregada
        FROM requisiciones_detalle rd
        JOIN requisiciones r ON r.id=rd.requisicion_id
        WHERE rd.producto_id=? AND r.estado='Entregada' AND r.fecha_entrega IS NOT NULL
        ORDER BY r.fecha_entrega
    """,
        (pid,),
    )
    entregas = cursor.fetchall()
    if not entregas:
        continue
    semanas = {}
    for fecha, cantidad in entregas:
        try:
            dt = datetime.strptime(fecha, "%Y-%m-%d")
        except ValueError:
            dt = datetime.strptime(fecha.split()[0], "%Y-%m-%d")
        semana = dt.isocalendar()[1]
        año = dt.year
        key = f"{año}-W{semana:02d}"
        semanas.setdefault(key, 0)
        semanas[key] += cantidad
    for sem, total in sorted(semanas.items()):
        ws.append([sku, nombre, sem, total])

wb.save("reporte_semanal_entregas.xlsx")
conn.close()
print("\n✅ Reporte Excel generado: reporte_semanal_entregas.xlsx")
