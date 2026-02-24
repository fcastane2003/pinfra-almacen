import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 100)
print("PROPUESTAS DE CORRECCIÓN ORTOGRÁFICA")
print("=" * 100)

# Propuestas de corrección
correcciones_propuestas = {
    "Lorenzo Cabrera Hernandez": "Lorenzo Cabrera Hernández",  # Falta tilde
    "María Patricia Pérez Rivea": "María Patricia Pérez Rivera",  # Typo: Rivea → Rivera
    "Oralia Martinez Rodriguez": "Oralia Martínez Rodríguez",  # Faltan tildes
}

print("\n✏️  CAMBIOS PROPUESTOS:\n")

for original, corregido in correcciones_propuestas.items():
    print(f"  ❌ '{original}'")
    print(f"  ✅ '{corregido}'\n")

print("=" * 100)
response = input("¿Aplicar estas correcciones? (S/N): ").strip().upper()

if response == "S":
    print("\n▶ Aplicando correcciones...")
    for original, corregido in correcciones_propuestas.items():
        cursor.execute(
            "UPDATE usuarios SET nombre = ? WHERE nombre = ?", (corregido, original)
        )
        print(f"  ✓ {original} → {corregido}")

    conn.commit()
    print("\n✅ Correcciones aplicadas a la BD")
else:
    print("\n❌ Operación cancelada")

conn.close()
