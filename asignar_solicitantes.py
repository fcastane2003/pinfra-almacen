import sqlite3
import openpyxl

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("ASIGNAR SOLICITANTES CORRECTOS")
print("=" * 60)

# Cargar Excel con nombres de solicitante
print("\nPaso 1: Cargando nombres del Excel...")
wb = openpyxl.load_workbook("Archivos Compartidos/REQUISICIONES_CORRECTAS.xlsx")
ws = wb.active

mapeo = {}  # id_requisicion -> nombre_solicitante
for row in range(2, 131):
    id_req = ws[f"B{row}"].value
    numero = ws[f"D{row}"].value
    nombre = ws[f"H{row}"].value

    if id_req and nombre:
        mapeo[id_req] = nombre

print(f"  [OK] {len(mapeo)} requisiciones con solicitante")

# Obtener usuarios existentes
print("\nPaso 2: Buscando usuarios...")
cursor.execute("SELECT id, nombre FROM usuarios")
usuarios = {row[1]: row[0] for row in cursor.fetchall()}
print(f"  Usuarios en BD: {len(usuarios)}")

# Mapear nombres a IDs (crear si no existen)
print("\nPaso 3: Asignando usuarios...")
actualizadas = 0
no_encontrados = set()

for id_req, nombre_solicitante in mapeo.items():
    # Buscar usuario por nombre
    usuario_id = usuarios.get(nombre_solicitante)

    if not usuario_id:
        # No encontrado
        no_encontrados.add(nombre_solicitante)
        # Usar el primero disponible como fallback
        usuario_id = list(usuarios.values())[0] if usuarios else 1

    # Actualizar
    cursor.execute(
        "UPDATE requisiciones SET solicitante_id = ? WHERE id = ?", (usuario_id, id_req)
    )
    actualizadas += 1

conn.commit()
print(f"  [OK] {actualizadas} requisiciones actualizadas")

if no_encontrados:
    print(f"\n⚠️  Usuarios NO encontrados ({len(no_encontrados)}):")
    for nombre in sorted(no_encontrados)[:5]:
        print(f"  - {nombre}")
    if len(no_encontrados) > 5:
        print(f"  ... y {len(no_encontrados)-5} más")

# Verificación
print("\nPaso 4: Verificación")
cursor.execute(
    """
    SELECT r.id, r.numero, u.nombre, r.estado 
    FROM requisiciones r
    JOIN usuarios u ON r.solicitante_id = u.id
    ORDER BY r.id DESC 
    LIMIT 5
"""
)
print("Primeras 5 (DESC):")
for id_, numero, nombre, estado in cursor.fetchall():
    print(f"  ID {id_:3d} → {numero} | {nombre} | {estado}")

conn.close()
print("\n" + "=" * 60)
print("[✓] SOLICITANTES ASIGNADOS")
