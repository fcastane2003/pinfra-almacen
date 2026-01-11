#!/usr/bin/env python
import sqlite3
from datetime import datetime

db_path = "instance/almacen_pinfra.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Resetear intentos fallidos
cursor.execute(
    """
    UPDATE usuarios
    SET intentos_fallidos = 0,
        bloqueado_hasta = NULL
    WHERE 1=1
"""
)

conn.commit()
print("✅ Intentos fallidos reseteados")
conn.close()
