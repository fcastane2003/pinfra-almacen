import sqlite3

conn = sqlite3.connect(r"instance\almacen_pinfra.db")
cursor = conn.cursor()

# Ver si hay requisiciones para producto 65
print("=== REQUISICIONES PARA PRODUCTO 65 ===")
cursor.execute(
    "SELECT rd.id, r.numero, rd.cantidad_solicitada, rd.cantidad_entregada, u.nombre, r.creado_en FROM requisiciones_detalle rd JOIN requisiciones r ON rd.requisicion_id = r.id JOIN usuarios u ON r.solicitante_id = u.id WHERE rd.producto_id = 65 ORDER BY r.creado_en DESC"
)

requisiciones = cursor.fetchall()
if requisiciones:
    print(f"✓ Encontradas {len(requisiciones)} requisiciones:")
    for row in requisiciones:
        print(
            f"   ID: {row[0]}, REQ: {row[1]}, Solicitado: {row[2]}, Entregado: {row[3]}, Usuario: {row[4]}, Fecha: {row[5]}"
        )
else:
    print("❌ No hay requisiciones para este producto")

# Ver si hay distribuciones de salida
print("\n=== DISTRIBUCIONES DE SALIDA PARA PRODUCTO 65 ===")
cursor.execute(
    "SELECT d.id, r.numero, l.numero_lote, d.cantidad_asignada, u.nombre, d.fecha_asignacion FROM distribucion_salidas_lote d JOIN trazabilidad_lotes_fifo l ON d.lote_id = l.id JOIN requisiciones_detalle rd ON d.requisicion_detalle_id = rd.id JOIN requisiciones r ON rd.requisicion_id = r.id JOIN usuarios u ON r.solicitante_id = u.id WHERE l.producto_id = 65 ORDER BY d.fecha_asignacion DESC"
)

distribuciones = cursor.fetchall()
if distribuciones:
    print(f"✓ Encontradas {len(distribuciones)} distribuciones:")
    for row in distribuciones:
        print(
            f"   Dist: {row[0]}, REQ: {row[1]}, Lote: {row[2]}, Cantidad: {row[3]}, Usuario: {row[4]}, Fecha: {row[5]}"
        )
else:
    print("❌ No hay distribuciones de salida para este producto")

# Verificar lotes FIFO
print("\n=== LOTES FIFO PARA PRODUCTO 65 ===")
cursor.execute(
    "SELECT id, numero_lote, cantidad_inicial, cantidad_disponible, cantidad_distribuida FROM trazabilidad_lotes_fifo WHERE producto_id = 65 ORDER BY fecha_entrada ASC"
)

lotes = cursor.fetchall()
if lotes:
    print(f"✓ Total lotes: {len(lotes)}")
    for row in lotes:
        print(
            f"   Lote {row[1]}: Inicial={row[2]}, Disponible={row[3]}, Distribuida={row[4]}"
        )

        # Ver cuántas distribuciones tiene este lote
        cursor.execute(
            "SELECT COUNT(*) FROM distribucion_salidas_lote WHERE lote_id = ?",
            (row[0],),
        )
        count = cursor.fetchone()[0]
        print(f"     - Distribuciones: {count}")

conn.close()
print("\n=== VERIFICACIÓN COMPLETADA ===")
