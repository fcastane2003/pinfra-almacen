import sqlite3
import os

db_path = os.path.join("instance", "almacen_pinfra.db")
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# Obtener ID de PROD-002
cursor.execute("SELECT id FROM productos WHERE sku = 'PROD-002'")
prod_id = cursor.fetchone()["id"]

# Movimientos
cursor.execute(
    """
    SELECT tipo, cantidad, referencia_tipo, referencia_id, fecha
    FROM movimientos_inventario
    WHERE producto_id = ?
    ORDER BY fecha
""",
    (prod_id,),
)

movimientos = cursor.fetchall()

print("=" * 80)
print("MOVIMIENTOS EN MOVIMIENTOS_INVENTARIO")
print("=" * 80)

saldo = 0
for mov in movimientos:
    if mov["tipo"] == "Entrada":
        saldo += mov["cantidad"]
        signo = "+"
    else:
        saldo -= mov["cantidad"]
        signo = "-"
    print(
        f"{signo}{mov['cantidad']:<5.0f} {mov['tipo']:<10} Ref: {mov['referencia_tipo']} - Saldo: {saldo:.0f}"
    )

print()
print("=" * 80)
print("CONCLUSIÓN")
print("=" * 80)
print(f"Stock Actual en BD: 5 botellas")
print(f"Stock Correcto Calculado: {saldo:.0f} botellas")
print(f"Diferencia: {5 - saldo:.0f} botellas EXTRA (error en la BD)")

print(
    """
SOLUCIÓN:
Ejecutar: UPDATE productos SET stock_actual = 3 WHERE id = 2
"""
)

conn.close()
