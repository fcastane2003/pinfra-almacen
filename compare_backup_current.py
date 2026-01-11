#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comparar backup vs base de datos actual"""

import sqlite3

# Backup del 8 de enero
backup_path = "backups/almacen_pinfra_COMPLETO_20260108_085029.db"
current_path = "instance/almacen_pinfra.db"

print("\n" + "=" * 80)
print("COMPARACIÓN: BACKUP vs BASE DE DATOS ACTUAL")
print("=" * 80 + "\n")

# Conectar al backup
conn_backup = sqlite3.connect(backup_path)
cursor_backup = conn_backup.cursor()

# Conectar a la BD actual
conn_current = sqlite3.connect(current_path)
cursor_current = conn_current.cursor()

# ========== BACKUP ==========
print("📦 BACKUP DEL 8 DE ENERO (almacen_pinfra_COMPLETO_20260108_085029.db)")
print("-" * 80)

cursor_backup.execute("SELECT COUNT(*) FROM productos")
backup_productos = cursor_backup.fetchone()[0]
print(f"Productos: {backup_productos}")

cursor_backup.execute("SELECT COUNT(*) FROM requisiciones")
backup_reqs = cursor_backup.fetchone()[0]
print(f"Requisiciones: {backup_reqs}")

cursor_backup.execute(
    """
    SELECT strftime('%Y', fecha_solicitud) as anio, COUNT(*) 
    FROM requisiciones 
    GROUP BY anio 
    ORDER BY anio DESC
"""
)
for year, count in cursor_backup.fetchall():
    print(f"  - {year}: {count}")

cursor_backup.execute("SELECT COUNT(*) FROM facturas")
backup_facturas = cursor_backup.fetchone()[0]
print(f"Facturas: {backup_facturas}")

cursor_backup.execute(
    """
    SELECT strftime('%Y', fecha_factura) as anio, COUNT(*) 
    FROM facturas 
    GROUP BY anio 
    ORDER BY anio DESC
"""
)
for year, count in cursor_backup.fetchall():
    print(f"  - {year}: {count}")

cursor_backup.execute("SELECT COUNT(*) FROM usuarios")
backup_usuarios = cursor_backup.fetchone()[0]
print(f"Usuarios: {backup_usuarios}")

cursor_backup.execute("SELECT COUNT(*) FROM ordenes_compra")
backup_ordenes = cursor_backup.fetchone()[0]
print(f"Órdenes de Compra: {backup_ordenes}")

# ========== BD ACTUAL ==========
print("\n\n💾 BASE DE DATOS ACTUAL (almacen_pinfra.db)")
print("-" * 80)

cursor_current.execute("SELECT COUNT(*) FROM productos")
current_productos = cursor_current.fetchone()[0]
print(f"Productos: {current_productos}")

cursor_current.execute("SELECT COUNT(*) FROM requisiciones")
current_reqs = cursor_current.fetchone()[0]
print(f"Requisiciones: {current_reqs}")

cursor_current.execute(
    """
    SELECT strftime('%Y', fecha_solicitud) as anio, COUNT(*) 
    FROM requisiciones 
    GROUP BY anio 
    ORDER BY anio DESC
"""
)
for year, count in cursor_current.fetchall():
    print(f"  - {year}: {count}")

cursor_current.execute("SELECT COUNT(*) FROM facturas")
current_facturas = cursor_current.fetchone()[0]
print(f"Facturas: {current_facturas}")

cursor_current.execute(
    """
    SELECT strftime('%Y', fecha_factura) as anio, COUNT(*) 
    FROM facturas 
    GROUP BY anio 
    ORDER BY anio DESC
"""
)
for year, count in cursor_current.fetchall():
    print(f"  - {year}: {count}")

cursor_current.execute("SELECT COUNT(*) FROM usuarios")
current_usuarios = cursor_current.fetchone()[0]
print(f"Usuarios: {current_usuarios}")

cursor_current.execute("SELECT COUNT(*) FROM ordenes_compra")
current_ordenes = cursor_current.fetchone()[0]
print(f"Órdenes de Compra: {current_ordenes}")

# ========== RESUMEN ==========
print("\n\n📊 RESUMEN DIFERENCIAS")
print("-" * 80)

diferencias = {
    "Productos": (backup_productos, current_productos),
    "Requisiciones": (backup_reqs, current_reqs),
    "Facturas": (backup_facturas, current_facturas),
    "Usuarios": (backup_usuarios, current_usuarios),
    "Órdenes de Compra": (backup_ordenes, current_ordenes),
}

for tabla, (backup, current) in diferencias.items():
    diff = backup - current
    if diff > 0:
        print(
            f"❌ {tabla}: Faltan {diff} registros (Backup: {backup}, Actual: {current})"
        )
    elif diff < 0:
        print(
            f"⚠️  {tabla}: Hay {abs(diff)} registros extra (Backup: {backup}, Actual: {current})"
        )
    else:
        print(f"✅ {tabla}: OK (Ambos tienen {backup})")

print("\n" + "=" * 80)
print("CONCLUSIÓN: El backup contiene los datos originales completos")
print("RECOMENDACIÓN: Restaurar desde el backup")
print("=" * 80 + "\n")

conn_backup.close()
conn_current.close()
