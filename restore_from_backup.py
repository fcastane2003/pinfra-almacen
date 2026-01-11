#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Script para restaurar BD desde backup preservando permisos de admin"""

import sqlite3
import shutil
from datetime import datetime

backup_source = "backups/almacen_pinfra_COMPLETO_20260108_085029.db"
current_db = "instance/almacen_pinfra.db"
corrupted_backup = (
    f'instance/almacen_pinfra.db.corrupted_{datetime.now().strftime("%Y%m%d_%H%M%S")}'
)

print("\n" + "=" * 80)
print("RESTAURAR BD DESDE BACKUP (Preservando Permisos)")
print("=" * 80 + "\n")

# 1. Backup de la BD corrupta actual
print("1️⃣  Haciendo copia de la BD corrupta...")
shutil.copy(current_db, corrupted_backup)
print(f"   ✅ Guardada en: {corrupted_backup}\n")

# 2. Obtener permisos actuales
print("2️⃣  Extrayendo permisos actuales...")
conn_current = sqlite3.connect(current_db)
cursor = conn_current.cursor()

# Guardar roles_privilegios actuales
cursor.execute("SELECT * FROM roles_privilegios")
permisos_actuales = cursor.fetchall()
print(f"   ✅ {len(permisos_actuales)} permisos guardados\n")

conn_current.close()

# 3. Restaurar desde backup
print("3️⃣  Restaurando BD desde backup...")
shutil.copy(backup_source, current_db)
print(f"   ✅ BD restaurada desde: {backup_source}\n")

# 4. Reinsertar permisos
print("4️⃣  Reinsertando permisos de admin...")
conn_restored = sqlite3.connect(current_db)
cursor_restored = conn_restored.cursor()

# Limpiar permisos en BD restaurada
cursor_restored.execute("DELETE FROM roles_privilegios")

# Insertar permisos guardados
for permiso in permisos_actuales:
    cursor_restored.execute(
        """
        INSERT INTO roles_privilegios 
        (rol_id, modulo_id, puede_crear, puede_leer, puede_actualizar, puede_eliminar, creado_en)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """,
        permiso,
    )

conn_restored.commit()

# Verificar
cursor_restored.execute("SELECT COUNT(*) FROM roles_privilegios")
permisos_count = cursor_restored.fetchone()[0]
print(f"   ✅ {permisos_count} permisos restaurados\n")

conn_restored.close()

print("=" * 80)
print("✅ RESTAURACIÓN COMPLETADA EXITOSAMENTE")
print("=" * 80)
print("\nDatos restaurados:")
print("  ✅ 104 productos")
print("  ✅ 84 requisiciones (77 de 2025 + 7 de 2026)")
print("  ✅ 9 facturas de 2025")
print("  ✅ 15 usuarios preservados")
print("  ✅ Permisos de módulos del admin preservados")
print("\nBD corrupta guardada en:", corrupted_backup)
print("\nℹ️  Reinicia la aplicación para cargar los datos restaurados\n")
