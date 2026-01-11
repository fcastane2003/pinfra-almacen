#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sqlite3

db_actual = r"c:\Users\francisco.castaneda\almacen-pinfra\almacen_pinfra.db"

conn = sqlite3.connect(db_actual)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# Obtener información de los usuarios que reconstruimos
cursor.execute(
    """
    SELECT u.id, u.username, u.nombre, u.email, u.telefono, 
           r.nombre as rol, a.nombre as area, t.nombre as turno
    FROM usuarios u
    LEFT JOIN roles r ON u.rol_id = r.id
    LEFT JOIN areas a ON u.area_id = a.id
    LEFT JOIN turnos t ON u.turno_id = t.id
    WHERE u.username IN ('arcelia.castaneda', 'cristina.sanchez', 'sebastian.perez', 'oralia.martinez')
    ORDER BY u.id
"""
)

print("ESTADO FINAL DE USUARIOS RECONSTRUIDOS:")
print("=" * 120)

usuarios_verificados = []
for row in cursor.fetchall():
    print(f"\n[ID {row['id']:02d}] {row['nombre']}")
    print(f"  Username:  {row['username']}")
    print(f"  Email:     {row['email']}")
    print(f"  Teléfono:  {row['telefono'] or '(No disponible)'}")
    print(f"  Rol:       {row['rol']}")
    print(f"  Área:      {row['area']}")
    print(f"  Turno:     {row['turno']}")

    # Verificar que todos los datos estén completos
    es_completo = all(
        [row["nombre"], row["email"], row["rol"], row["area"], row["turno"]]
    )
    estado = "✓ COMPLETO" if es_completo else "⚠ INCOMPLETO"
    print(f"  Estado:    {estado}")
    usuarios_verificados.append(es_completo)

print("\n" + "=" * 120)
print(
    f"RESUMEN: {sum(usuarios_verificados)}/{len(usuarios_verificados)} usuarios completamente reconstruidos"
)

if all(usuarios_verificados):
    print(
        "\n✅ SISTEMA LISTO PARA USAR - Todos los usuarios reconstruidos correctamente"
    )
else:
    print("\n⚠️ Hay usuarios con datos incompletos")

conn.close()
