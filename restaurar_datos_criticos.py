#!/usr/bin/env python3
"""
RESTAURACIÓN DE DATOS CRÍTICA
Restaurar los lotes FIFO originales que fueron eliminados incorrectamente
"""

from app import app, db
from src.models.compras import OrdenCompra
from src.models.trazabilidad_fifo import TrazabilidadLotesFifo
from datetime import datetime

print("\n" + "=" * 80)
print("RESTAURANDO LOTES FIFO ORIGINALES")
print("=" * 80)

# Datos de lotes originales conocidos (MUST RESTORE FROM BACKUP)
# Para PROD-065, sabíamos que tenía:
# - OC-859: 2000 unidades
# - OC-890: 4000 unidades
# - OC-908: 2000 unidades
# - OC-927: 264 unidades

LOTES_ORIGINALES = [
    {"producto_id": 65, "oc_numero": "OC-859", "cantidad": 2000, "oc_id": 1},
    {"producto_id": 65, "oc_numero": "OC-890", "cantidad": 4000, "oc_id": 4},
    {"producto_id": 65, "oc_numero": "OC-908", "cantidad": 2000, "oc_id": 7},
    {"producto_id": 65, "oc_numero": "OC-927", "cantidad": 264, "oc_id": 9},
]

with app.app_context():
    print("\n[ALERTA] Este script asume que conoces los datos originales.")
    print("Si NO tienes un backup, NO PUEDES restaurar automáticamente.")
    print("\n¿Tienes acceso a un backup de la BD? (Busca: almacen-pinfra.db.backup)")

    # Buscar si existe backup
    import os

    backup_path = "almacen-pinfra.db.backup"
    if os.path.exists(backup_path):
        print(f"\n[ENCONTRADO] Backup en: {backup_path}")
        print("RECOMENDACIÓN: Restaura manualmente usando:")
        print(f"  cp {backup_path} almacen-pinfra.db")
    else:
        print(f"\n[NO ENCONTRADO] Backup en: {backup_path}")
        print("\nSIN BACKUP, NECESITAS:")
        print("1. Acceso a un snapshot anterior de la BD")
        print("2. Logs de importación que muestren los datos originales")
        print("3. O un export SQL con CREATE TABLE statements")

    print("\n" + "=" * 80)
    print("ACCIÓN REQUERIDA:")
    print("1. Busca archivo de backup más reciente")
    print("2. Si existe, copia: cp backup.db almacen-pinfra.db")
    print("3. Restart del servidor para cargar datos restaurados")
    print("=" * 80)
