import sqlite3
import openpyxl

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

# Ver qué tiene ID 66
cursor.execute("SELECT numero FROM requisiciones WHERE id = 66")
bloqueador = cursor.fetchone()
if bloqueador:
    numero_bloqueador = bloqueador[0]
    print(f"ID 66 está en: {numero_bloqueador}")

    # Buscar su ID correcto en el Excel
    wb = openpyxl.load_workbook("Archivos Compartidos/REQUISICIONES_CORRECTAS.xlsx")
    ws = wb.active

    for row in range(2, 131):
        numero = ws[f"D{row}"].value
        id_correcto = ws[f"B{row}"].value
        if numero == numero_bloqueador:
            print(f"{numero_bloqueador} debería tener ID: {id_correcto}")
            # Cambiar el bloqueador a su ID correcto
            cursor.execute(
                "UPDATE requisiciones SET id = ? WHERE numero = ?",
                (id_correcto, numero_bloqueador),
            )
            print(f"  Asignado: {numero_bloqueador} → ID {id_correcto}")
            break

# Ahora asignar 66 a REQ-241125-066
cursor.execute("UPDATE requisiciones SET id = 66 WHERE numero = ?", ("REQ-241125-066",))
print("REQ-241125-066 → ID 66")

conn.commit()

# Verificación
cursor.execute("SELECT COUNT(*) FROM requisiciones WHERE id < 0")
negativos = cursor.fetchone()[0]
print(f"\nIDs negativos restantes: {negativos}")

if negativos == 0:
    print("\n[OK] TODOS LOS IDS ACTUALIZADOS CORRECTAMENTE")
    cursor.execute("SELECT COUNT(*) FROM requisiciones")
    print(f"Total: {cursor.fetchone()[0]} requisiciones")

conn.close()
