#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Verificar usuarios contra BD"""
import sqlite3
import sys
import io

# Configurar stdout para UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

# Usuarios de la tabla adjunta
usuarios_esperados = [
    {
        "nombre": "Administrator",
        "username": "admin",
        "rol": "Administrator",
        "area": "TI",
        "turno": "Nocturno",
    },
    {
        "nombre": "Cesar Carpio",
        "username": "cesar.carpio",
        "rol": "Coordinador",
        "area": "Servicios Generales",
        "turno": "Matutino",
    },
    {
        "nombre": "Francisco Castañeda",
        "username": "francisco.castaneda",
        "rol": "Almacén",
        "area": "Servicios Generales",
        "turno": "Matutino",
    },
    {
        "nombre": "Belem Garibay",
        "username": "belem.garibay",
        "rol": "Supervisor de Intendencia",
        "area": "Servicios Generales",
        "turno": "Matutino",
    },
    {
        "nombre": "Abel Rivera",
        "username": "abel.rivera",
        "rol": "Mantenimiento",
        "area": "Servicios Generales",
        "turno": "Matutino",
    },
    {
        "nombre": "Lorenzo Cabrera",
        "username": "lorenzo.cabrera",
        "rol": "Mantenimiento",
        "area": "Servicios Generales",
        "turno": "Vespertino",
    },
    {
        "nombre": "Arcelia Castañeda",
        "username": "arcelia.castañeda",
        "rol": "Auxiliar de intendencia",
        "area": "Servicios Generales",
        "turno": "Matutino",
    },
    {
        "nombre": "Armando Hernandez",
        "username": "armando.hernandez",
        "rol": "Auxiliar de intendencia",
        "area": "Servicios Generales",
        "turno": "Matutino",
    },
    {
        "nombre": "Cristina Sánchez",
        "username": "cristina.sánchez",
        "rol": "Auxiliar de intendencia",
        "area": "Servicios Generales",
        "turno": "Matutino",
    },
    {
        "nombre": "Patricia",
        "username": "patricia.patricia",
        "rol": "Auxiliar de intendencia",
        "area": "Servicios Generales",
        "turno": "Vespertino",
    },
    {
        "nombre": "Rodrigo Padilla Salazar",
        "username": "rodrigo.salazar",
        "rol": "Auxiliar de intendencia",
        "area": "Servicios Generales",
        "turno": "Vespertino",
    },
    {
        "nombre": "Rosa Isela",
        "username": "rosa.isela",
        "rol": "Auxiliar de intendencia",
        "area": "Servicios Generales",
        "turno": "Matutino",
    },
    {
        "nombre": "Sara Martinez",
        "username": "sara.martinez",
        "rol": "Auxiliar de intendencia",
        "area": "Servicios Generales",
        "turno": "Vespertino",
    },
    {
        "nombre": "Sebastian Pérez",
        "username": "sebastian.pérez",
        "rol": "Auxiliar de intendencia",
        "area": "Servicios Generales",
        "turno": "Vespertino",
    },
    {
        "nombre": "Oralia Martinez Rodriguez",
        "username": "oralia.martinez",
        "rol": "Auxiliar de Intendencia",
        "area": "Servicios Generales",
        "turno": "Vespertino",
    },
]

print("=" * 100)
print("VERIFICACION DE USUARIOS")
print("=" * 100)

conn = sqlite3.connect(r"c:\Users\francisco.castaneda\almacen-pinfra\almacen_pinfra.db")
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# Obtener todos los usuarios de la BD
cursor.execute(
    "SELECT u.id, u.nombre, u.username, r.nombre as rol_nombre, a.nombre as area_nombre, t.nombre as turno_nombre FROM usuarios u LEFT JOIN roles r ON u.rol_id = r.id LEFT JOIN areas a ON u.area_id = a.id LEFT JOIN turnos t ON u.turno_id = t.id ORDER BY u.username"
)
usuarios_bd = {row["username"]: dict(row) for row in cursor.fetchall()}

print(f"\n✓ Total usuarios en BD: {len(usuarios_bd)}")
print(f"✓ Total usuarios esperados: {len(usuarios_esperados)}\n")

print("=" * 100)
print("COTEJO DETALLADO")
print("=" * 100)

todas_coinciden = True

for exp in usuarios_esperados:
    username = exp["username"]
    bd_user = usuarios_bd.get(username)

    if bd_user:
        print(f"\n✅ {username:25s} - ENCONTRADO EN BD")
        print(f"   Nombre BD:      {bd_user['nombre']}")
        print(f"   Nombre esperado: {exp['nombre']}")

        # Verificar rol
        rol_ok = (
            bd_user["rol_nombre"]
            and exp["rol"].lower() in bd_user["rol_nombre"].lower()
        )
        print(
            f"   {'✓' if rol_ok else '✗'} Rol: {bd_user['rol_nombre'] or 'N/A':30s} (esperado: {exp['rol']})"
        )

        # Verificar área
        area_ok = bd_user["area_nombre"] == exp["area"]
        print(
            f"   {'✓' if area_ok else '✗'} Área: {bd_user['area_nombre'] or 'N/A':28s} (esperado: {exp['area']})"
        )

        # Verificar turno
        turno_ok = bd_user["turno_nombre"] == exp["turno"]
        print(
            f"   {'✓' if turno_ok else '✗'} Turno: {bd_user['turno_nombre'] or 'N/A':27s} (esperado: {exp['turno']})"
        )

        if not (rol_ok and area_ok and turno_ok):
            todas_coinciden = False
    else:
        print(f"\n❌ {username:25s} - NO ENCONTRADO EN BD")
        todas_coinciden = False

# Usuarios en BD pero no en lista esperada
usuarios_extra = set(usuarios_bd.keys()) - {u["username"] for u in usuarios_esperados}
if usuarios_extra:
    print(f"\n\n⚠️  USUARIOS EN BD QUE NO ESTAN EN LISTA ESPERADA:")
    for username in usuarios_extra:
        print(f"   - {username}")
    todas_coinciden = False

print("\n" + "=" * 100)
if todas_coinciden and not usuarios_extra:
    print("✅ VERIFICACION EXITOSA: Todos los usuarios coinciden correctamente")
elif not usuarios_extra:
    print("⚠️  VERIFICACION PARCIAL: Usuarios presentes pero algunos datos difieren")
else:
    print("⚠️  VERIFICACION CON DIFERENCIAS: Hay discrepancias en usuarios o datos")

print("=" * 100)

conn.close()
