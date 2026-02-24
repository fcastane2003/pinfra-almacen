"""

API Routes para Gestión de Permisos

Almacén PINFRA v2.0 - Con Validaciones Avanzadas y Matriz Dinámica

"""

from flask import Blueprint, request, jsonify

from flask_jwt_extended import jwt_required, get_jwt_identity

from src.models import db

from src.models.usuarios import Usuario, RolPrivilegio, Rol, AuditoriaPermiso

from src.utils.auth_decorators import require_role

from src.services.permission_matrix_service import MatrizPermisosService

from datetime import datetime

import logging


logger = logging.getLogger(__name__)


permisos_bp = Blueprint("permisos", __name__, url_prefix="/api/permisos")


# Módulos disponibles

MODULOS = [
    "inventario",
    "requisiciones",
    "compras",
    "usuarios",
    "reportes",
    "configuracion",
]


# Acciones disponibles por módulo

ACCIONES_POR_MODULO = {
    "inventario": ["crear", "leer", "actualizar", "eliminar"],
    "requisiciones": [
        "crear",
        "leer",
        "actualizar",
        "eliminar",
        "validar",
        "aprobar",
        "registrar_entrega",
        "confirmar_recepcion",
    ],
    "compras": ["crear", "leer", "actualizar", "eliminar", "validar"],
    "usuarios": ["crear", "leer", "actualizar", "eliminar", "cambiar_rol"],
    "reportes": ["crear", "leer", "actualizar", "eliminar"],
    "configuracion": ["crear", "leer", "actualizar", "eliminar"],
}


# Dependencias de permisos - si tiene X, debe tener Y

DEPENDENCIAS = {
    "actualizar": ["leer"],
    "eliminar": ["leer"],
    "aprobar": ["leer"],
    "validar": ["leer"],
    "registrar_entrega": ["leer"],
    "confirmar_recepcion": ["leer"],
}


# Permisos críticos que no deben removerse del admin

PERMISOS_CRITICOS = {
    "Administrador": {
        "usuarios": ["crear", "leer", "actualizar", "eliminar"],
        "requisiciones": ["aprobar", "leer"],
    }
}


def registrar_auditoria(usuario_id, accion, modulo, cambios, detalles=""):
    """Registrar cambios de permisos en auditoría"""

    try:

        auditoria = AuditoriaPermiso(
            usuario_id=usuario_id,
            accion=accion,
            modulo=modulo,
            cambios=cambios,
            detalles=detalles,
            timestamp=datetime.utcnow(),
        )

        db.session.add(auditoria)

        db.session.commit()

    except Exception as e:

        logger.error(f"Error registrando auditoría: {e}")


def validar_cambios_permisos(usuario, permisos_nuevos, permisos_actuales):
    """

    VALIDACIONES INTELIGENTES:

    1. No permitir quitar permisos críticos a Admin

    2. Validar dependencias (si quita leer, quita todo)

    3. Validar que no se bloquee a sí mismo si es Admin

    4. Advertir sobre cambios peligrosos

    """

    advertencias = []

    errores = []

    cambios = {}

    rol_nombre = usuario.rol_obj.nombre if usuario.rol_obj else "Sin rol"

    admin_actual = get_jwt_identity()

    for modulo, acciones in permisos_nuevos.items():

        if modulo not in MODULOS:

            continue

        for accion, permitido in acciones.items():

            accion_actual = permisos_actuales.get(modulo, {}).get(accion, False)

            if permitido == accion_actual:

                continue

            cambios[f"{modulo}:{accion}"] = {
                "antes": accion_actual,
                "despues": permitido,
            }

            # VALIDACIÓN 1: No quitar permisos críticos a Admin

            if rol_nombre == "Administrador":

                criticos = PERMISOS_CRITICOS.get("Administrador", {})

                if modulo in criticos and accion in criticos[modulo] and not permitido:

                    errores.append(
                        f"[ERROR] No se puede quitar el permiso '{accion}' en '{modulo}' del Administrador. "
                        f"Es un permiso crítico del sistema."
                    )

            # VALIDACIÓN 2: No quitar "leer" si tiene otros permisos

            if accion == "leer" and not permitido:

                tiene_otros = any(
                    acciones.get(a, False)
                    for a in ["crear", "actualizar", "eliminar", "validar", "aprobar"]
                    if a != accion
                )

                if tiene_otros:

                    errores.append(
                        f"[WARN] No se puede quitar 'leer' de '{modulo}' si tiene otros permisos. "
                        f"Quita primero los otros permisos."
                    )

            # VALIDACIÓN 3: Advertencia si Admin se bloquea a sí mismo

            if (
                int(admin_actual) == usuario.id
                and rol_nombre == "Administrador"
                and not permitido
            ):

                advertencias.append(
                    f"[WARN] ADVERTENCIA: Estás removiendo tu propio permiso '{accion}' en '{modulo}'. "
                    f"¡Podrías quedar bloqueado!"
                )

            # VALIDACIÓN 4: Advertencia sobre cambios en requisiciones

            if modulo == "requisiciones" and accion == "aprobar" and not permitido:

                otros_con_permiso = Usuario.query.filter(
                    Usuario.id != usuario.id,
                    Usuario.rol_obj.has(
                        Rol.nombre.in_(
                            ["Administrador", "Coordinador de Servicios Generales"]
                        )
                    ),
                ).count()

                if otros_con_permiso == 0:

                    advertencias.append(
                        f"[WARN] CRÍTICO: Serías el último usuario que puede aprobar requisiciones. "
                        f"El sistema podría quedar bloqueado."
                    )

    return {
        "valido": len(errores) == 0,
        "errores": errores,
        "advertencias": advertencias,
        "cambios": cambios,
    }


@permisos_bp.route("/usuario/<int:usuario_id>", methods=["GET"])
@jwt_required()
@require_role("Administrador")
def get_permisos_usuario(usuario_id):
    """Obtener matriz de permisos de un usuario"""

    try:

        usuario = Usuario.query.get(usuario_id)

        if not usuario:

            return jsonify({"error": "Usuario no encontrado"}), 404

        # Compilar permisos actuales

        permisos = {}

        for modulo in MODULOS:

            permisos[modulo] = {}

            for accion in ACCIONES_POR_MODULO.get(modulo, []):

                # Buscar permiso en BD

                privilegio = RolPrivilegio.query.filter_by(
                    rol_id=usuario.rol_id, modulo=modulo, accion=accion
                ).first()

                permisos[modulo][accion] = privilegio.permitido if privilegio else False

        return (
            jsonify(
                {
                    "usuario": {
                        "id": usuario.id,
                        "nombre": usuario.nombre,
                        "username": usuario.username,
                        "email": usuario.email,
                        "rol": usuario.rol_obj.nombre if usuario.rol_obj else "Sin rol",
                    },
                    "permisos": permisos,
                }
            ),
            200,
        )

    except Exception as e:

        return jsonify({"error": str(e)}), 500


@permisos_bp.route("/usuario/<int:usuario_id>/validar", methods=["POST"])
@jwt_required()
@require_role("Administrador")
def validar_cambios_permiso(usuario_id):
    """ANTES de guardar: Validar cambios propuestos (sin guardar)"""

    try:

        usuario = Usuario.query.get(usuario_id)

        if not usuario:

            return jsonify({"error": "Usuario no encontrado"}), 404

        data = request.get_json()

        permisos_nuevos = data.get("permisos", {})

        # Obtener permisos actuales

        permisos_actuales = {}

        for modulo in MODULOS:

            permisos_actuales[modulo] = {}

            for accion in ACCIONES_POR_MODULO.get(modulo, []):

                privilegio = RolPrivilegio.query.filter_by(
                    rol_id=usuario.rol_id, modulo=modulo, accion=accion
                ).first()

                permisos_actuales[modulo][accion] = (
                    privilegio.permitido if privilegio else False
                )

        # Validar cambios

        validacion = validar_cambios_permisos(
            usuario, permisos_nuevos, permisos_actuales
        )

        return jsonify(validacion), 200

    except Exception as e:

        return jsonify({"error": str(e)}), 500


@permisos_bp.route("/usuario/<int:usuario_id>", methods=["PUT"])
@jwt_required()
@require_role("Administrador")
def actualizar_permisos_usuario(usuario_id):
    """Actualizar permisos de un usuario (CON validaciones)"""

    try:

        usuario = Usuario.query.get(usuario_id)

        if not usuario:

            return jsonify({"error": "Usuario no encontrado"}), 404

        admin_id = int(get_jwt_identity())

        data = request.get_json()

        permisos = data.get("permisos", {})

        forzar = data.get("forzar", False)  # Para forzar cambios con advertencias

        # Obtener permisos actuales para validación

        permisos_actuales = {}

        for modulo in MODULOS:

            permisos_actuales[modulo] = {}

            for accion in ACCIONES_POR_MODULO.get(modulo, []):

                privilegio = RolPrivilegio.query.filter_by(
                    rol_id=usuario.rol_id, modulo=modulo, accion=accion
                ).first()

                permisos_actuales[modulo][accion] = (
                    privilegio.permitido if privilegio else False
                )

        # Validar cambios

        validacion = validar_cambios_permisos(usuario, permisos, permisos_actuales)

        # Si hay errores y no se fuerza, rechazar

        if not validacion["valido"] and not forzar:

            return (
                jsonify(
                    {
                        "error": "Validación fallida",
                        "errores": validacion["errores"],
                        "advertencias": validacion["advertencias"],
                        "cambios": validacion["cambios"],
                    }
                ),
                400,
            )

        # Si hay advertencias y se fuerza, registrar en auditoría

        if validacion["advertencias"] and forzar:

            registrar_auditoria(
                admin_id,
                "FORZAR_CAMBIOS_CON_ADVERTENCIAS",
                "multi",
                str(validacion["cambios"]),
                f"Se forzaron cambios a pesar de advertencias: {'; '.join(validacion['advertencias'])}",
            )

        # Aplicar cambios

        cambios_registrados = []

        for modulo, acciones in permisos.items():

            if modulo not in MODULOS:

                continue

            for accion, permitido in acciones.items():

                if accion not in ACCIONES_POR_MODULO.get(modulo, []):

                    continue

                privilegio = RolPrivilegio.query.filter_by(
                    rol_id=usuario.rol_id, modulo=modulo, accion=accion
                ).first()

                if privilegio:

                    if privilegio.permitido != permitido:

                        privilegio.permitido = permitido

                        cambios_registrados.append(f"{modulo}:{accion}={permitido}")

                else:

                    privilegio = RolPrivilegio(
                        rol_id=usuario.rol_id,
                        modulo=modulo,
                        accion=accion,
                        permitido=permitido,
                    )

                    db.session.add(privilegio)

                    cambios_registrados.append(f"{modulo}:{accion}=NUEVO:{permitido}")

        db.session.commit()

        # Registrar en auditoría

        registrar_auditoria(
            admin_id,
            "ACTUALIZAR_PERMISOS",
            "multi",
            str(validacion["cambios"]),
            f"Usuario: {usuario.nombre} ({usuario.username})",
        )

        return (
            jsonify(
                {
                    "mensaje": "Permisos actualizados correctamente",
                    "usuario_id": usuario_id,
                    "cambios": cambios_registrados,
                    "total_cambios": len(cambios_registrados),
                }
            ),
            200,
        )

    except Exception as e:

        db.session.rollback()

        return jsonify({"error": str(e)}), 500


@permisos_bp.route("/resumen", methods=["GET"])
@jwt_required()
@require_role("Administrador")
def resumen_permisos():
    """Obtener resumen de permisos por rol"""

    try:

        roles = Rol.query.all()

        resumen = {}

        for rol in roles:

            resumen[rol.nombre] = {
                "codigo": rol.codigo,
                "usuarios": len(rol.usuarios),
                "permisos": {},
            }

            for modulo in MODULOS:

                permisos_modulo = RolPrivilegio.query.filter_by(
                    rol_id=rol.id, modulo=modulo, permitido=True
                ).count()

                resumen[rol.nombre]["permisos"][modulo] = permisos_modulo

        return jsonify(resumen), 200

    except Exception as e:

        return jsonify({"error": str(e)}), 500


@permisos_bp.route("/matriz", methods=["GET"])
@jwt_required()
@require_role("Administrador")
def matriz_permisos_completa():
    """Obtener matriz completa de permisos por rol"""

    try:

        roles = Rol.query.all()

        matriz = {}

        for rol in roles:

            matriz[rol.nombre] = {}

            for modulo in MODULOS:

                matriz[rol.nombre][modulo] = {}

                for accion in ACCIONES_POR_MODULO.get(modulo, []):

                    privilegio = RolPrivilegio.query.filter_by(
                        rol_id=rol.id, modulo=modulo, accion=accion
                    ).first()

                    matriz[rol.nombre][modulo][accion] = (
                        privilegio.permitido if privilegio else False
                    )

        return jsonify(matriz), 200

    except Exception as e:

        return jsonify({"error": str(e)}), 500


# ============================================================
# NUEVAS RUTAS - MATRIZ DE PERMISOS DINÁMICA Y VISUAL
# ============================================================


@permisos_bp.route("/matriz-dinamica/<rol_nombre>", methods=["GET"])
@jwt_required()
@require_role("Administrador")
def obtener_matriz_dinamica(rol_nombre):
    """
    Obtiene matriz dinámica de permisos para un rol específico

    Retorna estructura JSON con:
    - Módulos disponibles
    - Acciones permitidas/denegadas
    - Iconos descriptivos
    - Estados visuales
    """
    try:
        # Validar que el rol existe
        rol = Rol.query.filter_by(nombre=rol_nombre).first()
        if not rol:
            return (
                jsonify(
                    {
                        "error": f'Rol "{rol_nombre}" no encontrado',
                        "roles_disponibles": [r.nombre for r in Rol.query.all()],
                    }
                ),
                404,
            )

        # Obtener matriz del servicio
        matriz = MatrizPermisosService.obtener_matriz_json(rol_nombre)

        return (
            jsonify(
                {
                    "rol": rol_nombre,
                    "descripcion": rol.descripcion,
                    "nivel_jerarquia": rol.nivel_jerarquia,
                    "matriz": matriz,
                    "timestamp": datetime.utcnow().isoformat(),
                }
            ),
            200,
        )

    except Exception as e:
        logger.error(f"Error en obtener_matriz_dinamica: {e}")
        return jsonify({"error": str(e)}), 500


@permisos_bp.route("/matriz-html/<rol_nombre>", methods=["GET"])
@jwt_required()
@require_role("Administrador")
def obtener_matriz_html(rol_nombre):
    """
    Obtiene matriz en formato HTML tabla con checkmarks

    Ideal para:
    - Visualización en navegador
    - Impresión directa
    - Integración con frontend visual
    """
    try:
        # Validar que el rol existe
        rol = Rol.query.filter_by(nombre=rol_nombre).first()
        if not rol:
            return jsonify({"error": f'Rol "{rol_nombre}" no encontrado'}), 404

        # Generar tabla HTML
        tabla_html = MatrizPermisosService.obtener_matriz_tabla_html(rol_nombre)

        html_completo = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>Matriz de Permisos - {rol_nombre}</title>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    margin: 20px;
                    background-color: #f5f5f5;
                }}
                .header {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 20px;
                    border-radius: 8px;
                    margin-bottom: 20px;
                }}
                .header h1 {{
                    margin: 0;
                    font-size: 28px;
                }}
                .header p {{
                    margin: 5px 0 0 0;
                    opacity: 0.9;
                }}
                .tabla-permisos {{
                    width: 100%;
                    background: white;
                    border-collapse: collapse;
                    border-radius: 8px;
                    overflow: hidden;
                    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
                }}
                .tabla-permisos th {{
                    background-color: #667eea;
                    color: white;
                    padding: 12px;
                    text-align: center;
                    font-weight: bold;
                    border: 1px solid #555;
                }}
                .tabla-permisos td {{
                    padding: 12px;
                    border: 1px solid #ddd;
                }}
                .tabla-permisos tr:hover {{
                    background-color: #f9f9f9;
                }}
                .tabla-permisos tr:first-child {{
                    background-color: #667eea;
                }}
                .tabla-permisos tbody tr:nth-child(odd) {{
                    background-color: #f9f9f9;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>✅ Matriz de Permisos - {rol_nombre}</h1>
                <p>Documentación oficial de accesos y permisos del rol</p>
            </div>
            {tabla_html}
            <p style="margin-top: 20px; font-size: 12px; color: #666;">
                Generado: {datetime.utcnow().strftime('%d de %B de %Y - %H:%M:%S UTC')}<br>
                Sistema: Almacén PINFRA v2.0
            </p>
        </body>
        </html>
        """

        return html_completo, 200, {"Content-Type": "text/html; charset=utf-8"}

    except Exception as e:
        logger.error(f"Error en obtener_matriz_html: {e}")
        return f"<p>Error: {str(e)}</p>", 500


@permisos_bp.route("/matriz-todos", methods=["GET"])
@jwt_required()
@require_role("Administrador")
def obtener_matriz_todos_roles():
    """
    Obtiene matriz completa de TODOS los roles

    Útil para:
    - Comparación entre roles
    - Auditoría del sistema
    - Documentación completa
    """
    try:
        roles = MatrizPermisosService.obtener_todos_roles()

        matrices = {}
        for rol_nombre in roles:
            rol = Rol.query.filter_by(nombre=rol_nombre).first()
            matrices[rol_nombre] = {
                "rol": rol_nombre,
                "nivel_jerarquia": rol.nivel_jerarquia if rol else 0,
                "matriz": MatrizPermisosService.obtener_matriz_json(rol_nombre),
            }

        return (
            jsonify(
                {
                    "total_roles": len(matrices),
                    "roles": matrices,
                    "timestamp": datetime.utcnow().isoformat(),
                }
            ),
            200,
        )

    except Exception as e:
        logger.error(f"Error en obtener_matriz_todos_roles: {e}")
        return jsonify({"error": str(e)}), 500


@permisos_bp.route("/validar-permiso", methods=["POST"])
@jwt_required()
def validar_permiso():
    """
    Valida si el usuario actual tiene un permiso específico

    Body JSON:
    {
        "modulo": "requisiciones",
        "accion": "aprobar"
    }
    """
    try:
        datos = request.get_json()
        modulo = datos.get("modulo")
        accion = datos.get("accion")

        usuario_id = get_jwt_identity()
        usuario = Usuario.query.get(usuario_id)

        if not usuario or not usuario.rol_obj:
            return (
                jsonify({"permiso": False, "razon": "Usuario no tiene rol asignado"}),
                403,
            )

        rol_nombre = usuario.rol_obj.nombre

        # Verificar permisos usando el servicio
        tiene_permiso = MatrizPermisosService.tiene_permiso(rol_nombre, modulo, accion)

        return (
            jsonify(
                {
                    "usuario": usuario.nombre,
                    "rol": rol_nombre,
                    "modulo": modulo,
                    "accion": accion,
                    "permiso": tiene_permiso,
                    "timestamp": datetime.utcnow().isoformat(),
                }
            ),
            200,
        )

    except Exception as e:
        logger.error(f"Error en validar_permiso: {e}")
        return jsonify({"error": str(e)}), 500


@permisos_bp.route("/reporte-completo", methods=["GET"])
@jwt_required()
@require_role("Administrador")
def obtener_reporte_completo():
    """
    Obtiene reporte exhaustivo con estadísticas de permisos

    Incluye:
    - Matriz completa de todos los roles
    - Estadísticas por rol
    - Porcentaje de acceso
    - Comparativas
    """
    try:
        reporte = MatrizPermisosService.generar_reporte_permisos_completo()

        return jsonify(reporte), 200

    except Exception as e:
        logger.error(f"Error en obtener_reporte_completo: {e}")
        return jsonify({"error": str(e)}), 500


@permisos_bp.route("/usuario/<int:usuario_id>/matriz", methods=["GET"])
@jwt_required()
@require_role("Administrador")
def obtener_matriz_usuario_especifico(usuario_id):
    """
    Obtiene matriz de permisos de un usuario específico

    Incluye:
    - Rol actual del usuario
    - Matriz completa de permisos
    - Información del usuario
    """
    try:
        usuario = Usuario.query.get(usuario_id)
        if not usuario:
            return jsonify({"error": "Usuario no encontrado"}), 404

        if not usuario.rol_obj:
            return jsonify({"error": "Usuario no tiene rol asignado"}), 400

        rol_nombre = usuario.rol_obj.nombre

        return (
            jsonify(
                {
                    "usuario": {
                        "id": usuario.id,
                        "nombre": usuario.nombre,
                        "email": usuario.email,
                        "rol": rol_nombre,
                        "activo": usuario.activo,
                    },
                    "matriz": MatrizPermisosService.obtener_matriz_json(rol_nombre),
                    "total_permisos": len(
                        [
                            p
                            for modulos in MatrizPermisosService.MATRIZ_PERMISOS.get(
                                rol_nombre, {}
                            ).values()
                            for p in modulos
                        ]
                    ),
                    "timestamp": datetime.utcnow().isoformat(),
                }
            ),
            200,
        )

    except Exception as e:
        logger.error(f"Error en obtener_matriz_usuario_especifico: {e}")
        return jsonify({"error": str(e)}), 500


@permisos_bp.route("/buscar-permiso", methods=["GET"])
@jwt_required()
@require_role("Administrador")
def buscar_permiso():
    """
    Busca qué roles tienen un permiso específico

    Parámetros query:
    - modulo: nombre del módulo
    - accion: acción a buscar

    Ejemplo: /api/permisos/buscar-permiso?modulo=requisiciones&accion=aprobar
    """
    try:
        modulo = request.args.get("modulo")
        accion = request.args.get("accion")

        if not modulo or not accion:
            return jsonify({"error": "Se requieren parámetros: modulo y accion"}), 400

        roles_con_permiso = []

        for rol_nombre in MatrizPermisosService.obtener_todos_roles():
            if MatrizPermisosService.tiene_permiso(rol_nombre, modulo, accion):
                rol = Rol.query.filter_by(nombre=rol_nombre).first()
                roles_con_permiso.append(
                    {
                        "rol": rol_nombre,
                        "nivel_jerarquia": rol.nivel_jerarquia if rol else 0,
                        "usuarios_count": (
                            Usuario.query.filter_by(
                                rol_id=rol.id if rol else None
                            ).count()
                            if rol
                            else 0
                        ),
                    }
                )

        return (
            jsonify(
                {
                    "modulo": modulo,
                    "accion": accion,
                    "roles_con_permiso": roles_con_permiso,
                    "total_roles": len(roles_con_permiso),
                    "timestamp": datetime.utcnow().isoformat(),
                }
            ),
            200,
        )

    except Exception as e:
        logger.error(f"Error en buscar_permiso: {e}")
        return jsonify({"error": str(e)}), 500


@permisos_bp.route("/permisos-usuario-actual", methods=["GET"])
@jwt_required()
def permisos_usuario_actual():
    """
    Obtiene los permisos REALES del usuario actual desde la BD
    Basados en su rol_id y tabla roles_privilegios

    Retorna:
    - Usuario actual (id, nombre, email, rol)
    - Matriz de permisos del usuario DESDE LA BASE DE DATOS
    - Sincronizado con tabla roles_privilegios
    """
    try:
        usuario_id = get_jwt_identity()
        # Convertir a integer porque get_jwt_identity() retorna string
        usuario = Usuario.query.get(int(usuario_id))

        if not usuario:
            return jsonify({"error": "Usuario no encontrado"}), 404

        if not usuario.rol_obj:
            return jsonify({"error": "Usuario no tiene rol asignado"}), 400

        rol_id = usuario.rol_id
        rol_nombre = usuario.rol_obj.nombre

        # Obtener permisos REALES de la BD para este rol
        permisos_bd = RolPrivilegio.query.filter_by(rol_id=rol_id).all()

        # Construir matriz desde BD
        matriz = {}
        for (
            modulo_key,
            modulo_info,
        ) in MatrizPermisosService.DESCRIPCIONES_MODULOS.items():
            matriz[modulo_key] = {
                "icono": modulo_info["icono"],
                "nombre": modulo_info["nombre"],
                "permisos": {},
            }

        # Llenar permisos desde BD
        for privilegio in permisos_bd:
            if privilegio.modulo in matriz:
                matriz[privilegio.modulo]["permisos"][
                    privilegio.accion
                ] = privilegio.permitido

        # Llenar acciones faltantes con False
        acciones_por_defecto = [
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
        for modulo in matriz:
            for accion in acciones_por_defecto:
                if accion not in matriz[modulo]["permisos"]:
                    matriz[modulo]["permisos"][accion] = False

        return (
            jsonify(
                {
                    "usuario": {
                        "id": usuario.id,
                        "nombre": usuario.nombre,
                        "email": usuario.email,
                        "rol": rol_nombre,
                    },
                    "matriz": matriz,
                    "timestamp": datetime.utcnow().isoformat(),
                }
            ),
            200,
        )

    except Exception as e:
        logger.error(f"Error en permisos_usuario_actual: {e}")
        return jsonify({"error": str(e)}), 500


@permisos_bp.route("/permisos-usuario/<int:usuario_id>/dinamica", methods=["GET"])
@jwt_required()
@require_role("Administrador")
def permisos_usuario_dinamica(usuario_id):
    """
    Obtiene los permisos REALES de un usuario específico desde la BD

    Admin puede ver permisos de cualquier usuario basados en su rol
    """
    try:
        usuario = Usuario.query.get(usuario_id)

        if not usuario:
            return jsonify({"error": "Usuario no encontrado"}), 404

        if not usuario.rol_obj:
            return jsonify({"error": "Usuario no tiene rol asignado"}), 400

        rol_id = usuario.rol_id
        rol_nombre = usuario.rol_obj.nombre

        # Obtener permisos REALES de la BD para este rol
        permisos_bd = RolPrivilegio.query.filter_by(rol_id=rol_id).all()

        # Construir matriz desde BD
        matriz = {}
        for (
            modulo_key,
            modulo_info,
        ) in MatrizPermisosService.DESCRIPCIONES_MODULOS.items():
            matriz[modulo_key] = {
                "icono": modulo_info["icono"],
                "nombre": modulo_info["nombre"],
                "permisos": {},
            }

        # Llenar permisos desde BD
        for privilegio in permisos_bd:
            if privilegio.modulo in matriz:
                matriz[privilegio.modulo]["permisos"][
                    privilegio.accion
                ] = privilegio.permitido

        # Llenar acciones faltantes con False
        acciones_por_defecto = [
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
        for modulo in matriz:
            for accion in acciones_por_defecto:
                if accion not in matriz[modulo]["permisos"]:
                    matriz[modulo]["permisos"][accion] = False

        return (
            jsonify(
                {
                    "usuario": {
                        "id": usuario.id,
                        "nombre": usuario.nombre,
                        "email": usuario.email,
                        "rol": rol_nombre,
                    },
                    "matriz": matriz,
                    "timestamp": datetime.utcnow().isoformat(),
                }
            ),
            200,
        )

    except Exception as e:
        logger.error(f"Error en permisos_usuario_dinamica: {e}")
        return jsonify({"error": str(e)}), 500
