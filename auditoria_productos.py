import sqlite3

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

print("Auditoría de trazabilidad de productos clave:")
print("-" * 80)
for sku, nombre in productos:
    cursor.execute("SELECT id, stock_actual FROM productos WHERE sku=?", (sku,))
    prod = cursor.fetchone()
    if not prod:
        print(f"{sku} ({nombre}): No encontrado en base de datos.")
        print("-" * 80)
        continue
    pid, stock_actual = prod
    cursor.execute(
        "SELECT SUM(cantidad) FROM movimientos_inventario WHERE producto_id=? AND tipo='INVENTARIO_INICIAL'",
        (pid,),
    )
    inv_inicial = cursor.fetchone()[0] or 0
    cursor.execute(
        "SELECT SUM(fd.cantidad) FROM facturas_detalle fd WHERE fd.producto_id=?",
        (pid,),
    )
    facturas = cursor.fetchone()[0] or 0
    cursor.execute(
        "SELECT SUM(rd.cantidad_entregada) FROM requisiciones_detalle rd JOIN requisiciones r ON r.id=rd.requisicion_id WHERE rd.producto_id=? AND r.estado='Entregada'",
        (pid,),
    )
    req_entregada = cursor.fetchone()[0] or 0
    calculado = inv_inicial + facturas - req_entregada
    print(f"SKU: {sku} | Nombre: {nombre}")
    print(f"  Inventario Inicial: {inv_inicial}")
    print(f"  Facturas: {facturas}")
    print(f"  Requisiciones Entregadas: {req_entregada}")
    print(f"  Inventario Actual: {stock_actual}")
    print(f"  Fórmula: {inv_inicial} + {facturas} - {req_entregada} = {calculado}")
    if abs(calculado - stock_actual) < 0.01:
        print("  ✅ Trazabilidad correcta")
    else:
        print(f"  ⚠ Diferencia detectada: {stock_actual - calculado}")
    print("-" * 80)
conn.close()
