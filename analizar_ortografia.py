import sqlite3
import re

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 100)
print("ANÁLISIS DE ORTOGRAFÍA EN NOMBRES DE SOLICITANTES")
print("=" * 100)

# Obtener todos los nombres únicos de solicitantes
cursor.execute(
    """
SELECT DISTINCT u.nombre
FROM usuarios u
WHERE u.nombre IS NOT NULL
ORDER BY u.nombre
"""
)

nombres = [row[0] for row in cursor.fetchall()]

print(f"\n📋 Total de solicitantes únicos: {len(nombres)}\n")

# Detectar posibles errores ortográficos
errores_potenciales = []

for nombre in nombres:
    problemas = []

    # Revisar tildes
    if (
        "á" in nombre
        or "é" in nombre
        or "í" in nombre
        or "ó" in nombre
        or "ú" in nombre
    ):
        pass  # OK, tiene tildes

    # Revisar mayúsculas
    palabras = nombre.split()
    for palabra in palabras:
        if (
            palabra
            and palabra[0].islower()
            and palabra not in ["de", "y", "la", "el", "a"]
        ):
            problemas.append(
                f"Mayúscula inicial: '{palabra}' debería ser '{palabra.capitalize()}'"
            )

    # Revisar espacios dobles
    if "  " in nombre:
        problemas.append("Espacios dobles detectados")

    # Revisar caracteres especiales raros
    if re.search(r"[^\w\s\áéíóúÁÉÍÓÚñÑ]", nombre):
        problemas.append("Caracteres especiales detectados")

    if problemas:
        errores_potenciales.append((nombre, problemas))

if errores_potenciales:
    print("⚠️  POSIBLES ERRORES DETECTADOS:\n")
    for nombre, problemas in errores_potenciales[:20]:  # Mostrar primeros 20
        print(f"  ❌ {nombre}")
        for prob in problemas:
            print(f"     └─ {prob}")
else:
    print("✅ No se detectaron errores ortográficos obvios\n")

print("\n" + "=" * 100)
print("LISTA DE TODOS LOS SOLICITANTES:")
print("=" * 100 + "\n")

for i, nombre in enumerate(nombres, 1):
    print(f"{i:3d}. {nombre}")

conn.close()
