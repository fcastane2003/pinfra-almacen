#!/usr/bin/env python
"""
Script: Actualizar Estados de Requisiciones
Cambia de "Entregada" a "Recibida" para reflejar recepciones completadas
"""
import sqlite3
import os
from datetime import datetime

db_path = "instance/almacen_pinfra.db"

if not os.path.exists(db_path):
    print("❌ Base de datos no encontrada")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=" * 80)
print("ACTUALIZAR ESTADOS: ENTREGADA → RECIBIDA")
print("=" * 80)
print()

# 1. Ver requisiciones actuales
print("[*] Estado actual de requisiciones...")
cursor.execute("SELECT estado, COUNT(*) FROM requisiciones GROUP BY estado")
for estado, count in cursor.fetchall():
    print(f"   {estado}: {count}")

print()

# 2. Identificar requisiciones en "Entregada"
print("[*] Procesando requisiciones en estado 'Entregada'...")
cursor.execute(
    "SELECT id, numero, estado FROM requisiciones WHERE estado = 'Entregada' ORDER BY id"
)
requisiciones_entregadas = cursor.fetchall()

if not requisiciones_entregadas:
    print("   ℹ️  No hay requisiciones en estado 'Entregada'")
else:
    print(f"   Encontradas: {len(requisiciones_entregadas)} requisiciones")
    print()

    # 3. Actualizar cada requisición
    print("[*] Actualizando requisiciones...")
    for req_id, numero, estado in requisiciones_entregadas:
        # Actualizar requisición
        cursor.execute(
            'UPDATE requisiciones SET estado = "Recibida" WHERE id = ?', (req_id,)
        )

        # Actualizar historial de estados
        cursor.execute(
            """INSERT INTO requisiciones_estados 
               (requisicion_id, estado_anterior, estado_nuevo, usuario_id, comentarios, fecha_cambio)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                req_id,
                "Entregada",
                "Recibida",
                1,
                "Actualización masiva: Estado reflejado",
                datetime.now(),
            ),
        )

        print(f"   ✅ REQ-{numero}: Entregada → Recibida")

    conn.commit()
    print()

# 4. Validar cambios
print("[*] Validando cambios...")
cursor.execute("SELECT estado, COUNT(*) FROM requisiciones GROUP BY estado")
print("   Estado actual después de actualización:")
for estado, count in cursor.fetchall():
    print(f"      {estado}: {count}")

print()

# 5. Contar cambios en historial
cursor.execute(
    "SELECT COUNT(*) FROM requisiciones_estados WHERE estado_nuevo = 'Recibida'"
)
total_recibidas = cursor.fetchone()[0]
print(f"[*] Total de registros en estado 'Recibida': {total_recibidas}")

print()
print("✅ ACTUALIZACIÓN COMPLETADA")
print()
print("Próximo paso:")
print("  - Reiniciar: python app.py")
print("  - Probar flujo: Entregar requisición → Solicitante confirma recepción")

conn.close()
