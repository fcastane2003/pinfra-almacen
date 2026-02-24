import sqlite3
from collections import defaultdict

conn = sqlite3.connect("instance/almacen_pinfra.db")
c = conn.cursor()

print("=== VALIDACIÓN DE SALIDAS POR REQUISICIONES ===")
print(
    "Verificando que los productos en requisiciones entregadas se descontaron correctamente"
)
print()

# Obtener todas las requisiciones entregadas con sus detalles
c.execute(
    """
    SELECT r.id, r.numero, r.fecha_entrega,
           dr.producto_id, p.nombre, dr.cantidad_solicitada, dr.cantidad_entregada
    FROM requisiciones r
    JOIN requisiciones_detalle dr ON r.id = dr.requisicion_id
    JOIN productos p ON dr.producto_id = p.id
    WHERE r.estado = 'Entregada'
    ORDER BY r.fecha_entrega, r.numero
"""
)

requisiciones_detalle = c.fetchall()

print(
    f"Requisiciones entregadas analizadas: {len(set(r[0] for r in requisiciones_detalle))}"
)
print(f"Total líneas de productos en requisiciones: {len(requisiciones_detalle)}")
print()

# Verificar movimientos de inventario para cada línea de requisición
validaciones_salidas = []
problemas_salidas = []

for (
    req_id,
    numero_req,
    fecha_entrega,
    producto_id,
    nombre,
    cant_solicitada,
    cant_entregada,
) in requisiciones_detalle:
    # Buscar movimientos de salida por esta requisición y producto
    c.execute(
        """
        SELECT SUM(mi.cantidad), COUNT(*)
        FROM movimientos_inventario mi
        WHERE mi.producto_id = ?
        AND mi.referencia_tipo = 'requisicion'
        AND mi.referencia_id = ?
        AND mi.tipo = 'SALIDA'
    """,
        (producto_id, req_id),
    )

    resultado = c.fetchone()
    cantidad_movimiento = resultado[0] if resultado[0] else 0
    num_movimientos = resultado[1] if resultado[1] else 0

    # La cantidad que debe haber sido descontada es la cantidad_entregada
    cantidad_esperada = cant_entregada if cant_entregada else cant_solicitada
    diferencia = cantidad_esperada - cantidad_movimiento

    if abs(diferencia) < 0.01:
        validaciones_salidas.append(
            {
                "requisicion": numero_req,
                "producto": nombre,
                "cantidad_entregada": cantidad_esperada,
                "cantidad_movimiento": cantidad_movimiento,
                "estado": "CORRECTO",
            }
        )
    else:
        problemas_salidas.append(
            {
                "requisicion": numero_req,
                "producto": nombre,
                "cantidad_entregada": cantidad_esperada,
                "cantidad_movimiento": cantidad_movimiento,
                "diferencia": diferencia,
                "num_movimientos": num_movimientos,
            }
        )

print("RESULTADOS DE VALIDACIÓN DE SALIDAS:")
print("=" * 80)
print(f"[OK] Salidas correctas: {len(validaciones_salidas)}")
print(f"[ERROR] Problemas encontrados: {len(problemas_salidas)}")
print()

if problemas_salidas:
    print("DETALLE DE PROBLEMAS EN SALIDAS:")
    print("-" * 80)
    print("Requisición | Producto               | Cant Ent | Cant Mov | Dif | Movs")
    print("-" * 80)
    for prob in problemas_salidas[:10]:  # Mostrar primeros 10
        print(
            f"{prob['requisicion'][:12]:<12} | {prob['producto'][:20]:<20} | {prob['cantidad_entregada']:>8} | {prob['cantidad_movimiento']:>8} | {prob['diferencia']:>+4} | {prob['num_movimientos']:>4}"
        )

    if len(problemas_salidas) > 10:
        print(f"... y {len(problemas_salidas) - 10} problemas más")

else:
    print("[OK] TODAS las salidas por requisiciones son correctas")

print("\n" + "=" * 80)

# Resumen por requisición
requisiciones_resumen = defaultdict(
    lambda: {
        "productos": 0,
        "total_entregado": 0,
        "total_movimientos": 0,
        "problemas": 0,
    }
)

for item in validaciones_salidas + problemas_salidas:
    requisiciones_resumen[item["requisicion"]]["productos"] += 1
    requisiciones_resumen[item["requisicion"]]["total_entregado"] += item[
        "cantidad_entregada"
    ]
    requisiciones_resumen[item["requisicion"]]["total_movimientos"] += item[
        "cantidad_movimiento"
    ]
    if "diferencia" in item and abs(item["diferencia"]) > 0.01:
        requisiciones_resumen[item["requisicion"]]["problemas"] += 1

print("RESUMEN POR REQUISICIÓN:")
print("-" * 80)
print("Requisición | Productos | Total Ent | Total Mov | Problemas")
print("-" * 80)
for req, datos in sorted(requisiciones_resumen.items()):
    problemas = "[ERROR]" if datos["problemas"] > 0 else "[OK]"
    print(
        f"{req[:12]:<12} | {datos['productos']:>9} | {datos['total_entregado']:>9} | {datos['total_movimientos']:>9} | {problemas}"
    )

print("\n" + "=" * 80)

# Análisis adicional: verificar que no hay salidas sin requisiciones entregadas
print("VERIFICACIÓN DE SALIDAS SIN REQUISICIONES:")
c.execute(
    """
    SELECT COUNT(*) FROM movimientos_inventario mi
    WHERE mi.tipo = 'SALIDA'
    AND mi.referencia_tipo = 'requisicion'
    AND mi.referencia_id NOT IN (
        SELECT id FROM requisiciones WHERE estado = 'Entregada'
    )
"""
)

salidas_sin_req = c.fetchone()[0]
print(f"Salidas por requisiciones no entregadas: {salidas_sin_req}")

if salidas_sin_req > 0:
    print(
        "⚠️  ADVERTENCIA: Hay salidas por requisiciones que no están marcadas como entregadas"
    )
else:
    print("[OK] Todas las salidas corresponden a requisiciones entregadas")

conn.close()
