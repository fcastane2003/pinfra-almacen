#!/usr/bin/env python3
"""
AUDITORÍA COMPLETA DEL SISTEMA - SOLO LECTURA
Fecha: 27 de enero de 2026
"""
import sqlite3

conn = sqlite3.connect(r"instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 60)
print("=== 5. DETALLE DE ESTADOS DE REQUISICIONES ===")
print("=" * 60)

cursor.execute(
    "SELECT id FROM requisiciones WHERE estado IS NULL OR estado = '' ORDER BY id"
)
vacias = cursor.fetchall()
print(f"\nRequisiciones SIN estado: {len(vacias)}")
if vacias:
    ids = [str(v[0]) for v in vacias]
    print(f"  IDs: {ids}")

cursor.execute("SELECT id FROM requisiciones WHERE estado = 'ENTREGADA' ORDER BY id")
entregadas = cursor.fetchall()
print(f"\nRequisiciones ENTREGADAS: {len(entregadas)}")
if entregadas:
    ids = [str(e[0]) for e in entregadas]
    print(f"  IDs: {ids}")

print("\n" + "=" * 60)
print("=== 6. VERIFICACIÓN DE INTEGRIDAD ===")
print("=" * 60)

# Requisiciones sin detalles
cursor.execute(
    """
    SELECT r.id FROM requisiciones r
    LEFT JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
    WHERE rd.id IS NULL
"""
)
sin_detalles = cursor.fetchall()
print(f"\nRequisiciones SIN detalles: {len(sin_detalles)}")
if sin_detalles:
    print(f"  IDs: {[s[0] for s in sin_detalles]}")

# Detalles huérfanos
cursor.execute(
    """
    SELECT DISTINCT rd.requisicion_id FROM requisiciones_detalle rd
    LEFT JOIN requisiciones r ON rd.requisicion_id = r.id
    WHERE r.id IS NULL
"""
)
huerfanos = cursor.fetchall()
print(f"Detalles huérfanos (sin requisición padre): {len(huerfanos)}")

# Productos referenciados que no existen
cursor.execute(
    """
    SELECT DISTINCT rd.producto_id FROM requisiciones_detalle rd
    LEFT JOIN productos p ON rd.producto_id = p.id
    WHERE p.id IS NULL
"""
)
prod_inexistentes = cursor.fetchall()
print(f"Productos referenciados inexistentes: {len(prod_inexistentes)}")

print("\n" + "=" * 60)
print("=== 7. DISTRIBUCIÓN DE DETALLES POR REQUISICIÓN ===")
print("=" * 60)

cursor.execute(
    """
    SELECT requisicion_id, COUNT(*) as count 
    FROM requisiciones_detalle 
    GROUP BY requisicion_id
    ORDER BY requisicion_id
"""
)
dist = cursor.fetchall()
print("\n  REQ ID: Cantidad de productos")
for req_id, count in dist[:20]:
    print(f"    REQ {req_id:3d}: {count} productos")
if len(dist) > 20:
    print(f"    ... (mostrando 20 de {len(dist)} requisiciones)")

# Estadísticas
counts = [d[1] for d in dist]
print(f"\n  Estadísticas:")
print(f"    Mínimo: {min(counts)} productos")
print(f"    Máximo: {max(counts)} productos")
print(f"    Promedio: {sum(counts)/len(counts):.1f} productos")
print(f"    Total detalles: {sum(counts)}")

print("\n" + "=" * 60)
print("=== 8. PRODUCTOS CON STOCK CERO ===")
print("=" * 60)

cursor.execute(
    "SELECT id, sku, nombre, stock_actual FROM productos WHERE stock_actual = 0 ORDER BY id"
)
sin_stock = cursor.fetchall()
print(f"\nProductos con stock = 0: {len(sin_stock)}")
for p in sin_stock[:10]:
    print(f"  ID {p[0]}: {p[1]} - {p[2][:40]}")
if len(sin_stock) > 10:
    print(f"  ... ({len(sin_stock)} productos en total)")

print("\n" + "=" * 60)
print("=== 9. ÓRDENES DE COMPRA ===")
print("=" * 60)

cursor.execute(
    "SELECT id, numero_orden, estado, proveedor_id FROM ordenes_compra ORDER BY id"
)
ordenes = cursor.fetchall()
print(f"\nTotal órdenes de compra: {len(ordenes)}")
for o in ordenes:
    print(f"  OC {o[0]}: {o[1]} - Estado: {o[2]}")

conn.close()

print("\n" + "=" * 60)
print("FIN DE AUDITORÍA - NO SE REALIZARON CAMBIOS")
print("=" * 60)
