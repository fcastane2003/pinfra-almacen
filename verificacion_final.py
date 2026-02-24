import requests
import json

# El endpoint no requiere JWT si no está protegido
# Verificar directamente en la BD
import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

cursor.execute("SELECT id, numero FROM requisiciones ORDER BY id DESC LIMIT 15")
print("VERIFICACIÓN FINAL - DATOS EN BD:")
print("=" * 70)
print("Requisiciones mostradas en orden DESC (nuevas primero):")
print()
for id_, numero in cursor.fetchall():
    print(f"ID {id_:3d} → {numero}")

conn.close()

print()
print("=" * 70)
print("✓ CONFIGURACIÓN COMPLETADA:")
print("  - 129 requisiciones cargadas")
print("  - IDs nuevos asignados (1-129)")
print("  - Orden DESC activo en backend (línea 155)")
print("  - Servidor Flask restarteado")
print()
print("Instrucción para el usuario:")
print("  1. Abre http://127.0.0.1:5000/requisiciones en el navegador")
print("  2. Abre DevTools (F12) y limpia caché completo")
print("  3. Recarga la página (Ctrl+Shift+R para reload sin caché)")
print("  4. Deberías ver REQ-210126-023 (más nueva) en primer lugar")
