#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sqlite3
import os

db_path = "instance/almacen_pinfra.db"

if not os.path.exists(db_path):
    print(f"Error: No se encuentra la BD en {db_path}")
    exit(1)

conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

output = []
output.append("=" * 80)
output.append("AUDITORIA DE FLUJO DE INVENTARIO")
output.append("=" * 80)

# REPORTE 1
output.append("\nREPORTE 1: INVENTARIO INICIAL")
output.append("-" * 80)

try:
    # Buscar OC-INICIAL
    cursor.execute(
        "SELECT * FROM `ordenes_compra` WHERE `numero` LIKE '%Inicial%' OR `numero` LIKE '%INICIAL%'"
    )
    oc_rows = cursor.fetchall()

    if oc_rows:
        for oc in oc_rows:
            output.append(f"\nOC Inicial: {oc['numero']}")
            output.append(f"Fecha: {oc['fecha_creacion']}")
            output.append(f"Proveedor: {oc['proveedor_id']}")

            # Lotes de esa OC
            cursor.execute(
                "SELECT * FROM `lotes` WHERE `orden_compra_id` = ?", (oc["id"],)
            )
            lotes = cursor.fetchall()
            output.append(f"Lotes encontrados: {len(lotes)}")

            if lotes:
                total_cant = sum(float(l["cantidad_inicial"]) for l in lotes)
                total_valor = sum(
                    float(l["cantidad_inicial"]) * float(l["costo_unitario"])
                    for l in lotes
                )
                output.append(f"Total cantidad: {total_cant:.2f}")
                output.append(f"Total valor: ${total_valor:.2f}")
            else:
                output.append("No hay lotes asociados a esta OC")
    else:
        output.append("\nNo se encontro OC-INICIAL")
except Exception as e:
    output.append(f"\nError en Reporte 1: {str(e)}")

# REPORTE 2
output.append("\n\nREPORTE 2: OC/FACTURA ACTUAL")
output.append("-" * 80)

try:
    cursor.execute("SELECT COUNT(*) as cnt FROM `lotes`")
    total_lotes = cursor.fetchone()["cnt"]
    output.append(f"\nTotal lotes: {total_lotes}")

    cursor.execute("SELECT SUM(CAST(cantidad_inicial AS FLOAT)) as total FROM `lotes`")
    result = cursor.fetchone()
    total_ingresado = float(result["total"]) if result["total"] else 0
    output.append(f"Total ingresado: {total_ingresado:.2f}")

    cursor.execute(
        "SELECT SUM(CAST(cantidad_disponible AS FLOAT)) as total FROM `lotes`"
    )
    result = cursor.fetchone()
    total_disponible = float(result["total"]) if result["total"] else 0
    output.append(f"Total disponible: {total_disponible:.2f}")

    total_consumido = total_ingresado - total_disponible
    output.append(f"Total consumido: {total_consumido:.2f}")

except Exception as e:
    output.append(f"\nError en Reporte 2: {str(e)}")
    total_ingresado = 0
    total_disponible = 0
    total_consumido = 0

# REPORTE 3
output.append("\n\nREPORTE 3: REQUISICIONES ENTREGADAS")
output.append("-" * 80)

try:
    cursor.execute(
        """
    SELECT COUNT(DISTINCT rd.requisicion_id) as cnt 
    FROM `requisiciones_detalle` rd 
    JOIN `requisiciones` r ON rd.requisicion_id = r.id 
    WHERE r.estado IN ('Entregada', 'ENTREGADA', 'Completada', 'COMPLETADA')
    """
    )
    result = cursor.fetchone()
    req_count = result["cnt"] if result["cnt"] else 0
    output.append(f"\nRequisiciones entregadas: {req_count}")

    cursor.execute(
        """
    SELECT SUM(CAST(rd.cantidad_solicitada AS FLOAT)) as total 
    FROM `requisiciones_detalle` rd 
    JOIN `requisiciones` r ON rd.requisicion_id = r.id 
    WHERE r.estado IN ('Entregada', 'ENTREGADA', 'Completada', 'COMPLETADA')
    """
    )
    result = cursor.fetchone()
    total_entregado = float(result["total"]) if result["total"] else 0
    output.append(f"Total entregado: {total_entregado:.2f}")

except Exception as e:
    output.append(f"\nError en Reporte 3: {str(e)}")
    total_entregado = 0

# VALIDACION
output.append("\n\nVALIDACION DEL FLUJO")
output.append("-" * 80)

output.append(f"\nIngresado:   {total_ingresado:.2f}")
output.append(f"Entregado:   {total_entregado:.2f}")
output.append(f"Disponible:  {total_disponible:.2f}")

balance = total_ingresado - total_entregado - total_disponible
output.append(f"\nBalance (debe ser ~0): {balance:.2f}")

if abs(balance) < 0.01:
    output.append("\n[OK] FLUJO CONSISTENTE")
    output.append("La ecuacion se cumple: Ingresado = Entregado + Disponible")
else:
    output.append(f"\n[!] ALERTA: Discrepancia de {abs(balance):.2f} unidades")

output.append("\n" + "=" * 80)
output.append("Reporte completado")
output.append("=" * 80)

# Imprimir y guardar
result_text = "\n".join(output)
print(result_text)

# Guardar a archivo
with open("REPORTES_INVENTARIO.txt", "w", encoding="utf-8") as f:
    f.write(result_text)

conn.close()
print("\n[OK] Reporte guardado en REPORTES_INVENTARIO.txt")
