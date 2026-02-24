#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para verificar y sincronizar permisos reales en la BD
con la matriz de permisos del sistema

Verifica:
1. Que todos los roles tengan sus permisos en roles_privilegios
2. Que los permisos por rol coincidan con MATRIZ_PERMISOS
3. Que usuarios específicos (como Cesar Carpio) tengan permisos asignados
"""

import sys
from datetime import datetime

# Configuración de path
sys.path.insert(0, "c:\\Users\\francisco.castaneda\\almacen-pinfra")

from app import app, db
from src.models.usuarios import Usuario, Rol, RolPrivilegio
from src.services.permission_matrix_service import MatrizPermisosService


def separator(titulo=""):
    """Imprime un separador visual"""
    if titulo:
        print(f"\n{'=' * 80}")
        print(f"  {titulo}")
        print(f"{'=' * 80}\n")
    else:
        print(f"\n{'-' * 80}\n")


def verificar_estructura_bd():
    """Verifica que la BD tenga la estructura correcta"""
    separator("VERIFICANDO ESTRUCTURA DE BASE DE DATOS")

    try:
        # Verificar usuarios
        usuarios = Usuario.query.all()
        print(f"✓ Total de usuarios en BD: {len(usuarios)}")

        # Verificar roles
        roles = Rol.query.all()
        print(f"✓ Total de roles en BD: {len(roles)}")

        # Verificar permisos asignados
        permisos = RolPrivilegio.query.all()
        print(f"✓ Total de registros en roles_privilegios: {len(permisos)}")

        # Listar roles
        print("\n📋 Roles disponibles:")
        for rol in roles:
            usuarios_count = Usuario.query.filter_by(rol_id=rol.id).count()
            permisos_count = RolPrivilegio.query.filter_by(rol_id=rol.id).count()
            print(
                f"  • {rol.nombre:30} | ID: {rol.id:2} | Usuarios: {usuarios_count:2} | Permisos: {permisos_count:2}"
            )

        return len(usuarios) > 0 and len(roles) > 0

    except Exception as e:
        print(f"✗ Error verificando BD: {e}")
        return False


def verificar_permisos_por_rol():
    """Verifica los permisos asignados a cada rol"""
    separator("PERMISOS ASIGNADOS POR ROL EN LA BD")

    roles = Rol.query.all()

    for rol in roles:
        print(f"\n📌 Rol: {rol.nombre} (ID: {rol.id})")

        permisos = RolPrivilegio.query.filter_by(rol_id=rol.id).all()

        if not permisos:
            print("   ⚠️  NO tiene permisos asignados en la BD")
            continue

        # Agrupar por módulo
        permisos_por_modulo = {}
        for permiso in permisos:
            if permiso.modulo not in permisos_por_modulo:
                permisos_por_modulo[permiso.modulo] = {}
            permisos_por_modulo[permiso.modulo][permiso.accion] = permiso.permitido

        # Mostrar permisos
        for modulo in sorted(permisos_por_modulo.keys()):
            acciones = permisos_por_modulo[modulo]
            permisos_otorgados = sum(1 for v in acciones.values() if v)
            total_acciones = len(acciones)
            print(f"\n   📦 {modulo}")

            for accion, permitido in sorted(acciones.items()):
                simbolo = "✓" if permitido else "✗"
                print(
                    f"      {simbolo} {accion:25} → {'PERMITIDO' if permitido else 'DENEGADO'}"
                )

            print(
                f"      Total: {permisos_otorgados}/{total_acciones} acciones permitidas"
            )


def buscar_usuario_especifico(nombre):
    """Busca y muestra detalles de un usuario específico"""
    separator(f"BÚSQUEDA DE USUARIO: {nombre}")

    usuarios = Usuario.query.filter(Usuario.nombre.ilike(f"%{nombre}%")).all()

    if not usuarios:
        print(f"✗ No se encontraron usuarios con el nombre '{nombre}'")
        return

    print(f"✓ Se encontraron {len(usuarios)} usuario(s):\n")

    for usuario in usuarios:
        print(f"\n👤 {usuario.nombre}")
        print(f"   Email: {usuario.email}")
        print(f"   Activo: {'✓ Sí' if usuario.activo else '✗ No'}")

        if usuario.rol_obj:
            print(f"   Rol: {usuario.rol_obj.nombre} (ID: {usuario.rol_obj.id})")

            # Permisos del rol
            permisos = RolPrivilegio.query.filter_by(rol_id=usuario.rol_obj.id).all()

            print(f"\n   Permisos del Rol ({len(permisos)} registros):")

            permisos_por_modulo = {}
            for permiso in permisos:
                if permiso.modulo not in permisos_por_modulo:
                    permisos_por_modulo[permiso.modulo] = []
                permisos_por_modulo[permiso.modulo].append(
                    {"accion": permiso.accion, "permitido": permiso.permitido}
                )

            for modulo in sorted(permisos_por_modulo.keys()):
                acciones = permisos_por_modulo[modulo]
                print(f"\n   📦 {modulo}")
                for accion in sorted(acciones, key=lambda x: x["accion"]):
                    simbolo = "✓" if accion["permitido"] else "✗"
                    print(f"      {simbolo} {accion['accion']}")
        else:
            print(f"   ⚠️  NO tiene rol asignado")


def sincronizar_permisos():
    """Sincroniza permisos de MATRIZ_PERMISOS a la BD"""
    separator("SINCRONIZACIÓN DE PERMISOS A BASE DE DATOS")

    contador = 0
    errores = 0

    try:
        for rol_nombre, modulos in MatrizPermisosService.MATRIZ_PERMISOS.items():
            rol = Rol.query.filter_by(nombre=rol_nombre).first()

            if not rol:
                print(f"⚠️  Rol '{rol_nombre}' no existe en BD")
                continue

            print(f"\n📌 Procesando rol: {rol_nombre}")

            # Eliminar permisos existentes para este rol
            RolPrivilegio.query.filter_by(rol_id=rol.id).delete()

            # Agregar nuevos permisos desde MATRIZ_PERMISOS
            for modulo, acciones in modulos.items():
                for accion in acciones:
                    try:
                        permiso = RolPrivilegio(
                            rol_id=rol.id, modulo=modulo, accion=accion, permitido=True
                        )
                        db.session.add(permiso)
                        contador += 1
                        print(f"  ✓ {modulo} > {accion}")
                    except Exception as e:
                        print(f"  ✗ Error en {modulo} > {accion}: {e}")
                        errores += 1

        db.session.commit()
        print(
            f"\n✓ Sincronización completada: {contador} permisos agregados, {errores} errores"
        )

    except Exception as e:
        db.session.rollback()
        print(f"✗ Error durante sincronización: {e}")
        errores += 1


def reporte_final():
    """Genera un reporte final de la situación"""
    separator("REPORTE FINAL DE PERMISOS")

    usuarios_total = Usuario.query.count()
    roles_total = Rol.query.count()
    permisos_total = RolPrivilegio.query.count()
    usuarios_activos = Usuario.query.filter_by(activo=True).count()

    print(f"📊 ESTADÍSTICAS GENERALES:")
    print(f"   • Total de usuarios: {usuarios_total}")
    print(f"   • Usuarios activos: {usuarios_activos}")
    print(f"   • Total de roles: {roles_total}")
    print(f"   • Registros de permisos (roles_privilegios): {permisos_total}")

    print(f"\n📋 MÓDULOS DEFINIDOS EN SISTEMA:")
    for modulo, info in MatrizPermisosService.DESCRIPCIONES_MODULOS.items():
        print(f"   {info['icono']} {modulo:25} - {info['nombre']}")

    print(f"\n🔐 ACCIONES DISPONIBLES:")
    acciones = set()
    for modulos in MatrizPermisosService.MATRIZ_PERMISOS.values():
        for acciones_list in modulos.values():
            acciones.update(acciones_list)

    for accion in sorted(acciones):
        print(f"   • {accion}")

    print(f"\n⚡ PRÓXIMOS PASOS:")
    print(f"   1. La nueva BD ahora tiene permisos reales sincronizados")
    print(f"   2. Usa MATRIZ_PERMISOS_DINAMICA.html para visualizar")
    print(f"   3. Los endpoints API cargarán datos desde roles_privilegios")
    print(f"   4. Los checkmarks se llenarán automáticamente")


def main():
    """Función principal"""
    with app.app_context():
        print("\n")
        print("╔" + "=" * 78 + "╗")
        print("║" + " " * 78 + "║")
        print(
            "║"
            + "  VERIFICADOR Y SINCRONIZADOR DE PERMISOS - ALMACÉN PINFRA".center(78)
            + "║"
        )
        print(
            "║" + f"  {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}".center(78) + "║"
        )
        print("║" + " " * 78 + "║")
        print("╚" + "=" * 78 + "╝")

        # Ejecutar verificaciones
        if verificar_estructura_bd():
            verificar_permisos_por_rol()

            # Búsqueda específica de Cesar Carpio
            buscar_usuario_especifico("Cesar")

            # Ofercer sincronización
            separator("OPCIONES DISPONIBLES")
            print("¿Deseas sincronizar los permisos desde MATRIZ_PERMISOS a la BD?")
            print(
                "Esto asignará los permisos definidos en el sistema a la tabla roles_privilegios."
            )
            respuesta = input("\n¿Proceder con sincronización? (s/n): ").lower()

            if respuesta == "s":
                sincronizar_permisos()

            reporte_final()

        print("\n" + "=" * 80)
        print("  FIN DEL REPORTE")
        print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
