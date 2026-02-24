#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AUDITORÍA COMPLETA DEL MÓDULO DE REQUISICIONES
"""

import sqlite3
import os
from datetime import datetime


def auditar_requisiciones():
    """Auditoría completa del módulo de Requisiciones"""

    print("🔍 AUDITORÍA COMPLETA DEL MÓDULO DE REQUISICIONES")
    print("=" * 70)
    print(f"Fecha de auditoría: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print("=" * 70)

    # 1. TABLAS RELACIONADAS
    print("\n1. 📊 TABLAS RELACIONADAS CON REQUISICIONES")
    print("-" * 50)

    conn = sqlite3.connect("almacen_pinfra.db")
    cursor = conn.cursor()

    # Buscar todas las tablas
    cursor.execute('SELECT name FROM sqlite_master WHERE type="table"')
    todas_tablas = [row[0] for row in cursor.fetchall()]

    # Filtrar tablas relacionadas con requisiciones
    tablas_requisiciones = [t for t in todas_tablas if "requisicion" in t.lower()]

    print("Tablas de Requisiciones:")
    for tabla in tablas_requisiciones:
        try:
            cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
            count = cursor.fetchone()[0]
            print(f"   • {tabla}: {count:,} registros")
        except Exception as e:
            print(f"   • {tabla}: Error - {e}")

    # Tablas relacionadas
    tablas_relacionadas = ["usuarios", "productos", "areas", "turnos", "roles", "lotes"]
    print("\nTablas relacionadas:")
    for tabla in tablas_relacionadas:
        if tabla in todas_tablas:
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
                count = cursor.fetchone()[0]
                print(f"   • {tabla}: {count:,} registros")
            except Exception as e:
                print(f"   • {tabla}: Error - {e}")
        else:
            print(f"   • {tabla}: No encontrada")

    # 2. ESTRUCTURA DE LA TABLA PRINCIPAL
    print("\n2. 🏗️ ESTRUCTURA DE LA TABLA REQUISICIONES")
    print("-" * 50)

    if "requisiciones" in todas_tablas:
        cursor.execute("PRAGMA table_info(requisiciones)")
        columnas = cursor.fetchall()
        print("Columnas de la tabla requisiciones:")
        for col in columnas:
            col_name = col[1]
            col_type = col[2]
            not_null = "NOT NULL" if col[3] else "NULL"
            default = f"DEFAULT {col[4]}" if col[4] else ""
            print(f"   • {col_name} ({col_type}) {not_null} {default}".strip())

    # 3. ESTADOS Y FLUJOS
    print("\n3. 🔄 ESTADOS Y FLUJOS DE REQUISICIONES")
    print("-" * 50)

    if "requisiciones" in todas_tablas:
        cursor.execute(
            "SELECT estado, COUNT(*) FROM requisiciones GROUP BY estado ORDER BY COUNT(*) DESC"
        )
        estados = cursor.fetchall()
        print("Distribución de estados:")
        for estado, count in estados:
            print(f"   • {estado}: {count:,} requisiciones")

    # 4. USUARIOS Y PERMISOS
    print("\n4. 👥 USUARIOS Y ROLES")
    print("-" * 50)

    if "usuarios" in todas_tablas and "roles" in todas_tablas:
        cursor.execute(
            """
            SELECT r.nombre, COUNT(u.id)
            FROM roles r
            LEFT JOIN usuarios u ON r.id = u.rol_id
            GROUP BY r.id, r.nombre
            ORDER BY COUNT(u.id) DESC
        """
        )
        roles_usuarios = cursor.fetchall()
        print("Usuarios por rol:")
        for rol, count in roles_usuarios:
            print(f"   • {rol}: {count} usuarios")

    # 5. ARCHIVOS DEL MÓDULO
    print("\n5. 📁 ARCHIVOS DEL MÓDULO")
    print("-" * 50)

    archivos_modulo = [
        "src/routes/requisiciones.py",
        "templates/modules/requisiciones.html",
        "templates/modules/captura_requisiciones.html",
        "static/js/requisiciones.js",
        "static/css/requisiciones.css",
    ]

    print("Archivos del módulo:")
    for archivo in archivos_modulo:
        if os.path.exists(archivo):
            tamano = os.path.getsize(archivo)
            print(f"   ✅ {archivo}: {tamano:,} bytes")
        else:
            print(f"   ❌ {archivo}: No encontrado")

    # 6. FUNCIONALIDADES IDENTIFICADAS
    print("\n6. ⚙️ FUNCIONALIDADES DEL MÓDULO")
    print("-" * 50)

    funcionalidades = [
        "✅ Listado de requisiciones con paginación",
        "✅ Sistema de permisos por roles",
        "✅ Estados: Pendiente, Aprobado, Rechazado, Entregada",
        "✅ Búsqueda por número de requisición",
        "✅ Estadísticas del módulo",
        "✅ Formulario de captura de nuevas requisiciones",
        "✅ Acciones: Ver, Editar, Aprobar, Rechazar, Entregar, Eliminar",
        "✅ Generación de PDFs",
        "✅ Exportación a Excel",
        "✅ Control de stock al entregar",
    ]

    for func in funcionalidades:
        print(f"   {func}")

    # 7. INTERFAZ DE USUARIO
    print("\n7. 🖥️ INTERFAZ DE USUARIO")
    print("-" * 50)

    print("Columnas en tabla principal:")
    columnas_tabla = [
        "• ID - Identificador único",
        "• Número/Folio - Código de requisición",
        "• Solicitante - Usuario que creó la requisición",
        "• Fecha - Fecha de creación",
        "• Estado - Estado actual del flujo",
        "• Acciones - Botones de acción según permisos",
    ]

    for col in columnas_tabla:
        print(f"   {col}")

    # 8. FLUJOS DE DATOS
    print("\n8. 🔄 FLUJOS DE DATOS")
    print("-" * 50)

    flujos = [
        "1. Usuario crea requisición → Estado: Pendiente",
        "2. Supervisor valida → Puede aprobar/rechazar",
        "3. Coordinador aprueba → Estado: Aprobado",
        "4. Almacén entrega productos → Estado: Entregada",
        "5. Solicitante confirma recepción → Estado: Completada",
        "6. Actualización automática de stock al entregar",
    ]

    for flujo in flujos:
        print(f"   {flujo}")

    # 9. PERMISOS POR ROL
    print("\n9. 🔐 PERMISOS POR ROL")
    print("-" * 50)

    permisos = [
        "• Administrador: Acceso total + eliminar",
        "• Coordinador: Aprobar/rechazar requisiciones",
        "• Supervisor de Intendencia: Ver/editar todas",
        "• Almacén: Marcar como entregada",
        "• Auxiliar de Intendencia: Solo crear/ver propias",
        "• Mantenimiento: Solo crear/ver propias",
    ]

    for perm in permisos:
        print(f"   {perm}")

    # 10. POSIBLES MEJORAS
    print("\n10. 🚀 POSIBLES MEJORAS IDENTIFICADAS")
    print("-" * 50)

    mejoras = [
        "1. 📍 Agregar columna Área/Departamento del solicitante",
        "2. 📦 Agregar columna Total de productos solicitados",
        "3. 🔍 Mejorar filtros: por fecha, estado, área, solicitante",
        "4. ⚡ Agregar columna Urgencia/Prioridad",
        "5. 📅 Mostrar fecha de última modificación",
        "6. 📋 Agregar resumen de productos solicitados",
        "7. 📊 Dashboard con métricas más detalladas",
        "8. 📧 Notificaciones por email de cambios de estado",
        "9. 📈 Reportes históricos y tendencias",
        "10. 🔄 Integración con calendario para fechas límite",
    ]

    for mejora in mejoras:
        print(f"   {mejora}")

    conn.close()

    print("\n" + "=" * 70)
    print("✅ AUDITORÍA COMPLETA DEL MÓDULO DE REQUISICIONES FINALIZADA")
    print("=" * 70)


if __name__ == "__main__":
    auditar_requisiciones()
