"""
Script para corregir fechas - Convertir DATETIME a DATE
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "instance", "almacen_pinfra.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

print("🔧 Corrigiendo fechas en tabla 'lotes'...")

# Ver algunos valores actuales
cursor.execute("SELECT id, fecha_entrada, fecha_vencimiento FROM lotes LIMIT 3")
print("\n📋 Valores actuales:")
for row in cursor.fetchall():
    print(f"  ID {row[0]}: entrada={row[1]}, vencimiento={row[2]}")

# Convertir DATETIME a DATE (tomar solo la parte de la fecha)
print("\n🔄 Convirtiendo fechas...")

# Para fecha_entrada - extraer solo la fecha
cursor.execute(
    """
    UPDATE lotes 
    SET fecha_entrada = SUBSTR(fecha_entrada, 1, 10)
    WHERE fecha_entrada LIKE '%T%'
"""
)

# Para fecha_vencimiento - extraer solo la fecha
cursor.execute(
    """
    UPDATE lotes 
    SET fecha_vencimiento = SUBSTR(fecha_vencimiento, 1, 10)
    WHERE fecha_vencimiento LIKE '%T%'
"""
)

conn.commit()

# Verificar resultados
cursor.execute("SELECT id, fecha_entrada, fecha_vencimiento FROM lotes LIMIT 3")
print("\n✅ Valores después de conversión:")
for row in cursor.fetchall():
    print(f"  ID {row[0]}: entrada={row[1]}, vencimiento={row[2]}")

conn.close()
print("\n✅ Fechas corregidas correctamente")
