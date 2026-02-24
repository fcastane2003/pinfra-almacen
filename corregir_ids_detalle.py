#!/usr/bin/env python3
"""
Corregir IDs de requisiciones_detalle para que sean consecutivos
Paco - 27 enero 2026
"""
import sqlite3
import shutil
from datetime import datetime

print("=== CORRECCION DE IDs REQUISICIONES_DETALLE ===")
print()

# 1. RESPALDO
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_name = f"instance/almacen_pinfra_BACKUP_{timestamp}.db"
shutil.copy("instance/almacen_pinfra.db", backup_name)
print(f"[1/5] Respaldo creado: {backup_name}")

# 2. CONECTAR Y OBTENER DATOS
conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

# Obtener todos los datos ordenados por requisicion_id
cursor.execute(
    """
    SELECT requisicion_id, producto_id, cantidad_solicitada, cantidad_entregada, 
           lotes_utilizados, observaciones, creado_en, actualizado_en
    FROM requisiciones_detalle 
    ORDER BY requisicion_id, id
"""
)
datos = cursor.fetchall()
print(f"[2/5] Datos obtenidos: {len(datos)} registros")

# 3. ELIMINAR TABLA VIEJA
cursor.execute("DROP TABLE requisiciones_detalle")
print("[3/5] Tabla vieja eliminada")

# 4. CREAR TABLA NUEVA
cursor.execute(
    """
    CREATE TABLE requisiciones_detalle (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        requisicion_id INTEGER NOT NULL,
        producto_id INTEGER NOT NULL,
        cantidad_solicitada NUMERIC(10, 2) NOT NULL,
        cantidad_entregada NUMERIC(10, 2),
        lotes_utilizados TEXT,
        observaciones TEXT,
        creado_en DATETIME NOT NULL,
        actualizado_en DATETIME NOT NULL,
        FOREIGN KEY (requisicion_id) REFERENCES requisiciones(id),
        FOREIGN KEY (producto_id) REFERENCES productos(id)
    )
"""
)
print("[4/5] Tabla nueva creada")

# 5. INSERTAR DATOS (IDs se asignan automáticamente 1, 2, 3...)
cursor.executemany(
    """
    INSERT INTO requisiciones_detalle 
    (requisicion_id, producto_id, cantidad_solicitada, cantidad_entregada, 
     lotes_utilizados, observaciones, creado_en, actualizado_en)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
""",
    datos,
)

conn.commit()
print("[5/5] Datos insertados con IDs consecutivos")

# VERIFICACIÓN
print()
print("=== VERIFICACION ===")
cursor.execute("SELECT MIN(id), MAX(id), COUNT(*) FROM requisiciones_detalle")
min_id, max_id, total = cursor.fetchone()
print(f"ID minimo: {min_id}")
print(f"ID maximo: {max_id}")
print(f"Total registros: {total}")

# Verificar consecutivos
cursor.execute("SELECT id FROM requisiciones_detalle ORDER BY id")
ids = [r[0] for r in cursor.fetchall()]
saltos = sum(1 for i in range(1, len(ids)) if ids[i] - ids[i - 1] > 1)
print(f"Saltos encontrados: {saltos}")

conn.close()

print()
if min_id == 1 and max_id == total and saltos == 0:
    print("*** CORRECCION COMPLETADA EXITOSAMENTE ***")
else:
    print("*** HUBO UN PROBLEMA ***")
