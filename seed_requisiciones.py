#!/usr/bin/env python
import sqlite3
from datetime import datetime

db_path = "instance/almacen_pinfra.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Crear requisiciones para Auxiliares
auxiliares = [10, 11, 12, 13]  # patricia, rodrigo, rosa, sara

for i, solicitante_id in enumerate(auxiliares, 1):
    num = f"REQ-070226-{i:03d}"

    # Insertar requisicion
    cursor.execute(
        """
        INSERT INTO requisiciones 
        (numero, solicitante_id, estado, observaciones, fecha_solicitud, creado_en, actualizado_en)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """,
        (
            num,
            solicitante_id,
            "Pendiente",
            f"Requisición de prueba #{i}",
            datetime.now().isoformat(),
            datetime.now().isoformat(),
            datetime.now().isoformat(),
        ),
    )

conn.commit()
conn.close()

print("✅ 4 requisiciones de prueba creadas exitosamente")
