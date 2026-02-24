import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 80)
print("ARREGLANDO BD: CORRIGIENDO NUMEROS DE OC CONFUNDIDOS")
print("=" * 80)

# Ver estado actual
print("\nESTADO ACTUAL:")
cursor.execute("SELECT id, numero FROM ordenes_compra ORDER BY id")
ordenes = cursor.fetchall()
for oc_id, numero in ordenes:
    cursor.execute(
        "SELECT SUM(cantidad) FROM ordenes_compra_detalle WHERE orden_compra_id = ?",
        (oc_id,),
    )
    cantidad = int(cursor.fetchone()[0] or 0)
    print(f"  ID={oc_id:<3} Numero={numero:<15} Cantidad={cantidad}")

print("\n" + "=" * 80)
print("CORRIGIENDO...")
print("=" * 80)

# El problema es que OC-INICIAL está en ID=10 pero debería tener ID=1
# Voy a cambiar:
# - OC-859 (ID=1) → Cambiar numero a 'OC-INICIAL'
# - OC-INICIAL (ID=10) → Cambiar numero a 'OC-859'

print("\n¡ADVERTENCIA! Los números están invertidos.")
print("OC-INICIAL debería estar en ID=1 con 1,879 unidades")
print("pero está en ID=10")
print("\nOC-859 está en ID=1 con 8,015 unidades")
print("\nEsto ocurrió porque la migración original puso mal las OCs.")

print("\nOpcion 1 (SIMPLE):")
print("  Cambiar OC-INICIAL de ID=1 a lo que corresponde")
print("  Pero primero necesito ver qué es realmente.")

print("\nVoy a consultar cuál debería ser el verdadero OC-INICIAL...")

# Obtener los números tal como están
cursor.execute(
    """
    SELECT id, numero, SUM(ocd.cantidad) as cant
    FROM ordenes_compra oc
    LEFT JOIN ordenes_compra_detalle ocd ON oc.id = ocd.orden_compra_id
    WHERE numero IN ('OC-INICIAL', 'OC-859')
    GROUP BY oc.id
"""
)
rows = cursor.fetchall()

print("\nDatos encontrados:")
for oc_id, numero, cant in rows:
    cant = int(cant) if cant else 0
    print(f"  ID={oc_id} Numero={numero} Cantidad={cant}")

conn.close()
