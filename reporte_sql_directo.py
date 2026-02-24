import sys

sys.path.insert(0, "c:\\Users\\francisco.castaneda\\almacen-pinfra")

import sqlite3

conn = sqlite3.connect("instance/almacen.db")
cursor = conn.cursor()

# Reportes de la BD sin usar ORM
print("REPORTE 1: INVENTARIO INICIAL\n")

# Encontrar OC-INICIAL
cursor.execute(
    "SELECT id, numero, fecha_creacion FROM ordenes_compra WHERE numero LIKE '%Inicial%' OR numero LIKE '%INICIAL%' LIMIT 1"
)
oc = cursor.fetchone()

if oc:
    oc_id, oc_num, oc_fecha = oc
    print(f"OC: {oc_num} ({oc_fecha})")

    # Lotes de esa OC
    cursor.execute("SELECT COUNT(*) FROM lotes WHERE orden_compra_id = ?", (oc_id,))
    lotes_count = cursor.fetchone()[0]

    cursor.execute(
        "SELECT SUM(cantidad_inicial) FROM lotes WHERE orden_compra_id = ?", (oc_id,)
    )
    total_cant = cursor.fetchone()[0] or 0

    print(f"Lotes encontrados: {lotes_count}")
    print(f"Total cantidad inicial: {total_cant:.2f}\n")
else:
    print("No se encontro OC-INICIAL\n")

# REPORTE 2
print("REPORTE 2: OC/FACTURA ACTUAL\n")

cursor.execute("SELECT COUNT(*) FROM lotes")
total_lotes = cursor.fetchone()[0]
print(f"Total lotes en BD: {total_lotes}")

cursor.execute("SELECT SUM(cantidad_inicial) FROM lotes")
total_ingresado = cursor.fetchone()[0] or 0
print(f"Total ingresado: {total_ingresado:.2f}")

cursor.execute("SELECT SUM(cantidad_disponible) FROM lotes")
total_disponible = cursor.fetchone()[0] or 0
print(f"Total disponible: {total_disponible:.2f}")

total_consumido = total_ingresado - total_disponible
print(f"Total consumido: {total_consumido:.2f}\n")

# REPORTE 3
print("REPORTE 3: REQUISICIONES ENTREGADAS\n")

cursor.execute(
    "SELECT COUNT(DISTINCT requisicion_id) FROM requisiciones_detalle rd JOIN requisiciones r ON rd.requisicion_id = r.id WHERE r.estado IN ('Entregada', 'ENTREGADA', 'Completada', 'COMPLETADA')"
)
req_count = cursor.fetchone()[0]
print(f"Requisiciones entregadas: {req_count}")

cursor.execute(
    "SELECT SUM(cantidad_solicitada) FROM requisiciones_detalle rd JOIN requisiciones r ON rd.requisicion_id = r.id WHERE r.estado IN ('Entregada', 'ENTREGADA', 'Completada', 'COMPLETADA')"
)
total_entregado = cursor.fetchone()[0] or 0
print(f"Total entregado: {total_entregado:.2f}\n")

# VALIDACION
print("VALIDACION DEL FLUJO\n")
balance = total_ingresado - total_entregado - total_disponible

print(f"Ingresado: {total_ingresado:.2f}")
print(f"Entregado: {total_entregado:.2f}")
print(f"Disponible: {total_disponible:.2f}")
print(f"Balance (debe ser cercano a 0): {balance:.2f}\n")

if abs(balance) < 0.01:
    print("OK: Flujo consistente - Ingresado = Entregado + Disponible")
else:
    print(f"ALERTA: Discrepancia de {abs(balance):.2f} unidades")

conn.close()

print("\nScript completado exitosamente")
