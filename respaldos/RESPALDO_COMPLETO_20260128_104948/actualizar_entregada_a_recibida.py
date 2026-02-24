#!/usr/bin/env python
"""
Actualizar Requisiciones: Entregada -> Recibida
"""
import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 80)
print("ACTUALIZAR ESTADOS: ENTREGADA → RECIBIDA")
print("=" * 80)
print()

# Ver requisiciones actuales
print("[*] Estado actual de requisiciones...")
cursor.execute("SELECT estado, COUNT(*) FROM requisiciones GROUP BY estado")
for estado, count in cursor.fetchall():
    print(f"   {estado}: {count}")

print()

# Contar requisiciones en Entregada
cursor.execute(
    'SELECT id, numero, estado FROM requisiciones WHERE estado = "Entregada" ORDER BY id'
)
requisiciones_entregadas = cursor.fetchall()

if requisiciones_entregadas:
    print(
        f"[*] Encontradas: {len(requisiciones_entregadas)} requisiciones en Entregada"
    )
    print()
    print("[*] Actualizando requisiciones...")

    for req_id, numero, estado in requisiciones_entregadas:
        cursor.execute(
            'UPDATE requisiciones SET estado = "Recibida" WHERE id = ?', (req_id,)
        )
        cursor.execute(
            """INSERT INTO requisiciones_estados 
                   (requisicion_id, estado_anterior, estado_nuevo, usuario_id, comentarios, fecha_cambio, creado_en, actualizado_en)
                   VALUES (?, ?, ?, ?, ?, datetime("now"), datetime("now"), datetime("now"))""",
            (
                req_id,
                "Entregada",
                "Recibida",
                1,
                "Actualización masiva: Estado reflejado",
            ),
        )
        print(f"   + REQ-{numero}: Entregada → Recibida")

    conn.commit()
    print()
else:
    print("[*] No hay requisiciones en estado Entregada")
    print()

# Validar
cursor.execute("SELECT estado, COUNT(*) FROM requisiciones GROUP BY estado")
print("[*] Estado actual después de actualización:")
for estado, count in cursor.fetchall():
    print(f"   {estado}: {count}")

print()
print("✓ ACTUALIZACIÓN COMPLETADA")

conn.close()
