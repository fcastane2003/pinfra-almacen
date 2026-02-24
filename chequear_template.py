with open("templates/modules/inventario.html", "r", encoding="utf-8") as f:
    content = f.read()

print("=" * 80)
print("VERIFICACIÓN DEL TEMPLATE LOCAL")
print("=" * 80)
print()

checks = [
    ("MARCADOR_VERIFICACION", "Marcador de verificación"),
    ('id="campoBusqueda"', "Campo búsqueda"),
    ("?v=5.0", "Versión v5.0"),
]

for patron, desc in checks:
    encontrado = patron in content
    status = "✓" if encontrado else "✗"
    print(f"{status} {desc}")

print()
if all(patron in content for patron, _ in checks):
    print("✓ TEMPLATE OK - TODOS LOS CAMBIOS PRESENTES")
else:
    print("✗ TEMPLATE INCOMPLETO")
print("=" * 80)
