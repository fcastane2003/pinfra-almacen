#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Agregar usuarios faltantes a BD actual"""
import sqlite3
import sys
import io
from datetime import datetime
from werkzeug.security import generate_password_hash

# Configurar stdout para UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

print("=" * 100)
print("AGREGAR USUARIOS FALTANTES A BD ACTUAL")
print("=" * 100)

# Datos de los usuarios a agregar (extraídos de BD nueva)
usuarios_nuevos = [
    {
        "codigo": "USR007",
        "nombre": "Arcelia Castañeda",
        "username": "arcelia.castaneda",
        "email": "arcelia.castañeda@pinfra.com.mx",
        "telefono": "555-0106",
        "rol_nombre": "Auxiliar de Intendencia",
        "area_nombre": "Servicios Generales",
        "turno_nombre": "Matutino",
    },
    {
        "codigo": "USR009",
        "nombre": "Cristina Sánchez",
        "username": "cristina.sanchez",
        "email": "cristina.sánchez@pinfra.com.mx",
        "telefono": "555-0108",
        "rol_nombre": "Auxiliar de Intendencia",
        "area_nombre": "Servicios Generales",
        "turno_nombre": "Matutino",
    },
    {
        "codigo": "USR014",
        "nombre": "Sebastian Pérez",
        "username": "sebastian.perez",
        "email": "sebastian.pérez@pinfra.com.mx",
        "telefono": "555-0113",
        "rol_nombre": "Auxiliar de Intendencia",
        "area_nombre": "Servicios Generales",
        "turno_nombre": "Vespertino",
    },
]

# Datos para actualizar Oralia
oralia_actualizar = {
    "username": "oralia.martinez",
    "telefono": None,
    "area_nombre": "Servicios Generales",
    "turno_nombre": "Vespertino",
}

try:
    conn = sqlite3.connect(
        r"c:\Users\francisco.castaneda\almacen-pinfra\almacen_pinfra.db"
    )
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    print("\n✓ Conectado a BD actual")

    # Obtener IDs de roles, áreas y turnos en BD actual
    print("\nObteniendo IDs de catálogos...")

    cursor.execute(
        "SELECT id, nombre FROM roles WHERE nombre = 'Auxiliar de Intendencia'"
    )
    rol_auxiliar = cursor.fetchone()
    if not rol_auxiliar:
        print("✗ Rol 'Auxiliar de Intendencia' no encontrado")
        sys.exit(1)
    rol_id = rol_auxiliar["id"]
    print(f"  ✓ Rol 'Auxiliar de Intendencia' ID: {rol_id}")

    cursor.execute("SELECT id, nombre FROM areas WHERE nombre = 'Servicios Generales'")
    area_sg = cursor.fetchone()
    if not area_sg:
        print("✗ Área 'Servicios Generales' no encontrada")
        sys.exit(1)
    area_id = area_sg["id"]
    print(f"  ✓ Área 'Servicios Generales' ID: {area_id}")

    cursor.execute(
        "SELECT id, nombre FROM turnos WHERE nombre IN ('Matutino', 'Vespertino')"
    )
    turnos = {row["nombre"]: row["id"] for row in cursor.fetchall()}
    print(f"  ✓ Turnos encontrados: {list(turnos.keys())}")

    # Agregar usuarios nuevos
    print("\n" + "=" * 100)
    print("AGREGANDO USUARIOS NUEVOS:")
    print("=" * 100)

    ahora = datetime.now().isoformat()
    password_hash = generate_password_hash("Temporal123!")

    for usuario in usuarios_nuevos:
        turno_id = turnos.get(usuario["turno_nombre"])
        if not turno_id:
            print(f"✗ Turno '{usuario['turno_nombre']}' no encontrado")
            continue

        # Insertar usuario
        cursor.execute(
            """
            INSERT INTO usuarios (
                codigo, nombre, username, email, telefono, password_hash,
                rol_id, area_id, turno_id, activo, debe_cambiar_password, creado_en, actualizado_en
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                usuario["codigo"],
                usuario["nombre"],
                usuario["username"],
                usuario["email"],
                usuario["telefono"],
                password_hash,
                rol_id,
                area_id,
                turno_id,
                1,  # activo
                1,  # debe_cambiar_password
                ahora,
                ahora,
            ),
        )

        print(f"\n✓ {usuario['username']}")
        print(f"  Nombre: {usuario['nombre']}")
        print(f"  Email:  {usuario['email']}")
        print(f"  Tel:    {usuario['telefono']}")
        print(f"  Rol:    {usuario['rol_nombre']}")
        print(f"  Área:   {usuario['area_nombre']}")
        print(f"  Turno:  {usuario['turno_nombre']}")

    # Actualizar Oralia
    print("\n" + "=" * 100)
    print("ACTUALIZANDO DATOS DE ORALIA MARTINEZ:")
    print("=" * 100)

    turno_id_oralia = turnos.get(oralia_actualizar["turno_nombre"])
    if turno_id_oralia:
        cursor.execute(
            """
            UPDATE usuarios 
            SET 
                area_id = ?,
                turno_id = ?,
                actualizado_en = ?
            WHERE username = ?
        """,
            (area_id, turno_id_oralia, ahora, oralia_actualizar["username"]),
        )

        print(f"\n✓ {oralia_actualizar['username']}")
        print(f"  Área agregada: {oralia_actualizar['area_nombre']}")
        print(f"  Turno agregado: {oralia_actualizar['turno_nombre']}")

    # Confirmar cambios
    conn.commit()

    print("\n" + "=" * 100)
    print("✓ TODOS LOS CAMBIOS GUARDADOS CORRECTAMENTE")
    print("=" * 100)

    # Verificar
    print("\nVERIFICACION DE USUARIOS AGREGADOS:")
    cursor.execute(
        """
        SELECT u.username, u.nombre, r.nombre as rol, a.nombre as area, t.nombre as turno
        FROM usuarios u
        LEFT JOIN roles r ON u.rol_id = r.id
        LEFT JOIN areas a ON u.area_id = a.id
        LEFT JOIN turnos t ON u.turno_id = t.id
        WHERE u.username IN ('arcelia.castaneda', 'cristina.sanchez', 'sebastian.perez', 'oralia.martinez')
        ORDER BY u.username
    """
    )

    for row in cursor.fetchall():
        print(f"\n  {row['username']:30s} | {row['nombre']:30s}")
        print(
            f"    Rol: {row['rol']:30s} | Área: {row['area']:25s} | Turno: {row['turno']}"
        )

    conn.close()

except Exception as e:
    print(f"\n✗ ERROR: {e}")
    import traceback

    traceback.print_exc()
    sys.exit(1)
