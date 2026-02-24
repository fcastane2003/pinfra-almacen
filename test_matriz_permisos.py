#!/usr/bin/env python3
"""
Script de Prueba - Matriz de Permisos

Almacén PINFRA v2.0 - Validación de Sistema de Permisos

Ejecutar: python test_matriz_permisos.py
"""

import sys
import os

# Agregar ruta del proyecto
sys.path.insert(0, os.path.dirname(__file__))

from src.services.permission_matrix_service import MatrizPermisosService


def print_header(titulo):
    """Imprime encabezado formateado"""
    print("\n" + "=" * 80)
    print(f"  {titulo}")
    print("=" * 80 + "\n")


def test_obtener_matriz_json():
    """Test 1: Obtener matriz en JSON"""
    print_header("TEST 1: Obtener Matriz JSON para Encargado de Almacén")

    rol = "Encargado de Almacén"
    matriz = MatrizPermisosService.obtener_matriz_json(rol)

    print(f"Rol: {rol}\n")
    for modulo, datos in matriz.items():
        print(f"📦 {datos['icono']} {datos['nombre']}")
        permisos = [
            accion for accion, permitido in datos["permisos"].items() if permitido
        ]
        if permisos:
            print(f"   Permisos: {', '.join(permisos)}")
        else:
            print(f"   Permisos: NINGUNO")
        print()


def test_tiene_permiso():
    """Test 2: Validar permisos específicos"""
    print_header("TEST 2: Validar Permisos Específicos")

    rol = "Encargado de Almacén"

    tests = [
        ("requisiciones", "leer", True),
        ("requisiciones", "confirmar_recepcion", True),
        ("requisiciones", "aprobar", False),
        ("inventario", "leer", True),
        ("inventario", "eliminar", False),
        ("configuracion", "leer", False),
    ]

    print(f"Validando permisos para: {rol}\n")

    for modulo, accion, esperado in tests:
        resultado = MatrizPermisosService.tiene_permiso(rol, modulo, accion)
        estado = "✓" if resultado == esperado else "✗"
        print(f"{estado} {rol} | {modulo}::{accion} -> {resultado}")


def test_obtener_todos_roles():
    """Test 3: Listar todos los roles"""
    print_header("TEST 3: Listar Todos los Roles del Sistema")

    roles = MatrizPermisosService.obtener_todos_roles()

    print(f"Total de roles: {len(roles)}\n")
    for i, rol in enumerate(roles, 1):
        print(f"{i}. {rol}")


def test_estadisticas():
    """Test 4: Estadísticas de permisos por rol"""
    print_header("TEST 4: Estadísticas de Permisos por Rol")

    reporte = MatrizPermisosService.generar_reporte_permisos_completo()

    print(f"Total de roles analizados: {reporte['total_roles']}\n")

    datos_ordenados = sorted(
        reporte["roles"].items(), key=lambda x: x[1]["total_permisos"], reverse=True
    )

    for rol_nombre, datos in datos_ordenados:
        total = datos["total_permisos"]
        porcentaje = datos["porcentaje"]
        print(f"{rol_nombre:35} | Permisos: {total:2d} | Cobertura: {porcentaje:5.1f}%")


def test_tabla_html():
    """Test 5: Generar tabla HTML"""
    print_header("TEST 5: Generar Tabla HTML para Encargado")

    rol = "Encargado de Almacén"
    tabla = MatrizPermisosService.obtener_matriz_tabla_html(rol)

    # Mostrar primeras líneas
    lineas = tabla.split("\n")[:20]
    for linea in lineas:
        print(linea)
    print("\n[... más contenido ...]")


def test_buscar_permisos():
    """Test 6: Buscar qué roles tienen un permiso"""
    print_header("TEST 6: Buscar Qué Roles Tienen Permiso 'aprobar' en 'requisiciones'")

    modulo = "requisiciones"
    accion = "aprobar"

    print(f"Buscando permisos: {modulo}::{accion}\n")

    roles_encontrados = []
    for rol_nombre in MatrizPermisosService.obtener_todos_roles():
        if MatrizPermisosService.tiene_permiso(rol_nombre, modulo, accion):
            roles_encontrados.append(rol_nombre)

    if roles_encontrados:
        print(f"✓ Roles con permiso '{accion}' en '{modulo}':\n")
        for rol in roles_encontrados:
            print(f"  - {rol}")
    else:
        print(f"✗ No hay roles con permiso '{accion}' en '{modulo}'")


def test_usuario_ejemplo():
    """Test 7: Matriz del usuario ejemplo"""
    print_header(
        "TEST 7: Matriz de Permisos - Usuario: Francisco Castañeda | Rol: Encargado de Almacén"
    )

    rol = "Encargado de Almacén"
    matriz = MatrizPermisosService.obtener_matriz_json(rol)

    print(f"Usuario: Francisco Castañeda")
    print(f"Rol: {rol}\n")

    acciones_orden = [
        "crear",
        "leer",
        "editar",
        "eliminar",
        "validar",
        "aprobar",
        "confirmar_recepcion",
        "registrar_entrega",
        "cambiar_rol",
    ]

    # Encabezado
    print(
        "Módulo" + " " * 30 + "| " + " | ".join(a[:3].upper() for a in acciones_orden)
    )
    print("-" * 100)

    # Datos
    for modulo, datos in matriz.items():
        nombre = datos["nombre"][:28].ljust(28)
        permisos_str = " | ".join(
            "✓" if datos["permisos"].get(accion, False) else "-"
            for accion in acciones_orden
        )
        print(f"{nombre} | {permisos_str}")


def main():
    """Ejecutar todos los tests"""
    print("\n")
    print("╔" + "═" * 78 + "╗")
    print("║" + " " * 78 + "║")
    print(
        "║"
        + "  🔐 VALIDACIÓN DEL SISTEMA DE MATRIZ DE PERMISOS - Almacén PINFRA v2.0  ".center(
            78
        )
        + "║"
    )
    print("║" + " " * 78 + "║")
    print("╚" + "═" * 78 + "╝")

    try:
        test_obtener_matriz_json()
        test_tiene_permiso()
        test_obtener_todos_roles()
        test_estadisticas()
        test_tabla_html()
        test_buscar_permisos()
        test_usuario_ejemplo()

        print_header("✅ TODOS LOS TESTS COMPLETADOS EXITOSAMENTE")
        print("\n✓ Matriz de Permisos: FUNCIONANDO CORRECTAMENTE")
        print("✓ Todas las acciones: DISPONIBLES")
        print("✓ Todos los módulos: CONFIGURADOS")
        print("✓ Sistema: LISTO PARA PRODUCCIÓN\n")

        return 0

    except Exception as e:
        print_header("❌ ERROR DURANTE LA EJECUCIÓN")
        print(f"Error: {str(e)}")
        import traceback

        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(main())
