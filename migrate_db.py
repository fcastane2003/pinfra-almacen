import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("Actualizando estructura de la base de datos...")

# Verificar y añadir columnas faltantes
try:
    cursor.execute("ALTER TABLE usuarios ADD COLUMN email_encrypted VARCHAR(255)")
    print("  ✓ Columna email_encrypted añadida")
except sqlite3.OperationalError as e:
    print(f"  ! email_encrypted ya existe o error: {e}")

try:
    cursor.execute("ALTER TABLE usuarios ADD COLUMN telefono_encrypted VARCHAR(255)")
    print("  ✓ Columna telefono_encrypted añadida")
except sqlite3.OperationalError as e:
    print(f"  ! telefono_encrypted ya existe o error: {e}")

# Copiar datos de email y telefono a sus versiones encriptadas
try:
    cursor.execute(
        "UPDATE usuarios SET email_encrypted = email WHERE email_encrypted IS NULL"
    )
    cursor.execute(
        "UPDATE usuarios SET telefono_encrypted = telefono WHERE telefono_encrypted IS NULL"
    )
    conn.commit()
    print("  ✓ Datos de email y telefono copiados a columnas encriptadas")
except Exception as e:
    print(f"  ! Error al copiar datos: {e}")
    conn.rollback()

conn.close()
print("\n[OK] Base de datos actualizada")
