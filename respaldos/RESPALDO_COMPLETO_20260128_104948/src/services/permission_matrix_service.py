"""
Servicio de Matriz de Permisos Dinámica

Almacén PINFRA v2.0 - Gestión Completa de Permisos por Rol

Define la matriz completa de permisos para cada rol del sistema
"""

from enum import Enum
from typing import Dict, List, Set


class Accion(Enum):
    """Acciones disponibles en el sistema"""

    CREAR = "crear"
    LEER = "leer"
    EDITAR = "editar"
    ELIMINAR = "eliminar"
    VALIDAR = "validar"
    APROBAR = "aprobar"
    CONFIRMAR_RECEPCION = "confirmar_recepcion"
    REGISTRAR_ENTREGA = "registrar_entrega"
    CAMBIAR_ROL = "cambiar_rol"


class Modulo(Enum):
    """Módulos del sistema"""

    ORDENES_COMPRA = "ordenes_compra"
    CONFIGURACION = "configuracion"
    INVENTARIO = "inventario"
    REPORTES = "reportes"
    REQUISICIONES = "requisiciones"
    USUARIOS = "usuarios"


class MatrizPermisosService:
    """
    Servicio centralizado para gestionar la matriz de permisos
    por rol, función y privilegios
    """

    # MATRIZ MAESTRA DE PERMISOS POR ROL
    MATRIZ_PERMISOS = {
        "Administrador": {
            "ordenes_compra": ["crear", "leer", "editar", "eliminar", "validar"],
            "configuracion": ["crear", "leer", "editar", "eliminar"],
            "inventario": ["crear", "leer", "editar", "eliminar"],
            "reportes": ["crear", "leer", "editar", "eliminar"],
            "requisiciones": [
                "crear",
                "leer",
                "editar",
                "eliminar",
                "validar",
                "aprobar",
                "confirmar_recepcion",
                "registrar_entrega",
            ],
            "usuarios": ["crear", "leer", "editar", "eliminar", "cambiar_rol"],
        },
        "Coordinador": {
            "ordenes_compra": ["crear", "leer", "editar", "validar"],
            "configuracion": [],  # Sin acceso
            "inventario": ["leer"],
            "reportes": ["leer"],
            "requisiciones": ["crear", "leer", "editar", "validar", "aprobar"],
            "usuarios": ["leer"],
        },
        "Supervisor": {
            "ordenes_compra": ["leer", "validar"],
            "configuracion": [],  # Sin acceso
            "inventario": ["leer", "editar"],
            "reportes": ["leer"],
            "requisiciones": ["leer", "validar"],
            "usuarios": ["leer"],
        },
        "Almacén": {
            "ordenes_compra": ["leer"],
            "configuracion": [],  # Sin acceso
            "inventario": ["leer", "registrar_entrega"],
            "reportes": [],  # Sin acceso
            "requisiciones": ["leer", "confirmar_recepcion"],
            "usuarios": [],  # Sin acceso
        },
        "Usuario": {
            "ordenes_compra": ["leer"],
            "configuracion": [],  # Sin acceso
            "inventario": ["leer"],
            "reportes": ["leer"],
            "requisiciones": ["crear", "leer"],
            "usuarios": [],  # Sin acceso
        },
        "Supervisor de Mantenimiento": {
            "ordenes_compra": ["leer"],
            "configuracion": [],  # Sin acceso
            "inventario": ["leer"],
            "reportes": ["leer"],
            "requisiciones": ["leer"],
            "usuarios": ["leer"],
        },
        "Mantenimiento": {
            "ordenes_compra": [],  # Sin acceso
            "configuracion": [],  # Sin acceso
            "inventario": ["leer"],
            "reportes": [],  # Sin acceso
            "requisiciones": ["crear", "leer"],
            "usuarios": [],  # Sin acceso
        },
        "Supervisor de Intendencia": {
            "ordenes_compra": ["leer"],
            "configuracion": [],  # Sin acceso
            "inventario": ["leer"],
            "reportes": ["leer"],
            "requisiciones": ["leer"],
            "usuarios": ["leer"],
        },
        "Auxiliar de Intendencia": {
            "ordenes_compra": [],  # Sin acceso
            "configuracion": [],  # Sin acceso
            "inventario": ["leer"],
            "reportes": [],  # Sin acceso
            "requisiciones": ["crear", "leer"],
            "usuarios": [],  # Sin acceso
        },
    }

    # Descripción de acciones
    DESCRIPCIONES_ACCIONES = {
        "crear": {
            "icono": "➕",
            "nombre": "Crear",
            "descripcion": "Crear nuevos registros",
        },
        "leer": {
            "icono": "👁️",
            "nombre": "Ver",
            "descripcion": "Visualizar información",
        },
        "editar": {
            "icono": "✏️",
            "nombre": "Editar",
            "descripcion": "Modificar registros existentes",
        },
        "eliminar": {
            "icono": "🗑️",
            "nombre": "Eliminar",
            "descripcion": "Eliminar registros",
        },
        "validar": {
            "icono": "✅",
            "nombre": "Validar",
            "descripcion": "Validar requisiciones",
        },
        "aprobar": {
            "icono": "👍",
            "nombre": "Aprobar",
            "descripcion": "Aprobar requisiciones",
        },
        "confirmar_recepcion": {
            "icono": "✔️",
            "nombre": "Confirmar Recepción",
            "descripcion": "Confirmar recepción de compras",
        },
        "registrar_entrega": {
            "icono": "📦",
            "nombre": "Registrar Entrega",
            "descripcion": "Registrar entrega de requisiciones",
        },
        "cambiar_rol": {
            "icono": "🔄",
            "nombre": "Cambiar Rol",
            "descripcion": "Cambiar rol de usuario",
        },
    }

    # Descripción de módulos
    DESCRIPCIONES_MODULOS = {
        "ordenes_compra": {
            "icono": "🛒",
            "nombre": "Órdenes de Compra",
            "descripcion": "Gestión de órdenes de compra",
        },
        "configuracion": {
            "icono": "⚙️",
            "nombre": "Configuración",
            "descripcion": "Configuración del sistema",
        },
        "inventario": {
            "icono": "📦",
            "nombre": "Control de Inventario",
            "descripcion": "Gestión de inventario y stock",
        },
        "reportes": {
            "icono": "📊",
            "nombre": "Generación de Reportes",
            "descripcion": "Generación y consulta de reportes",
        },
        "requisiciones": {
            "icono": "📋",
            "nombre": "Gestión de Requisiciones",
            "descripcion": "Gestión de requisiciones internas",
        },
        "usuarios": {
            "icono": "👥",
            "nombre": "Administración de Usuarios",
            "descripcion": "Gestión de usuarios y roles",
        },
    }

    @classmethod
    def obtener_matriz_usuario(cls, rol_nombre: str) -> Dict:
        """
        Obtiene la matriz completa de permisos para un rol específico

        Returns:
            Dict con estructura completa de módulos y acciones
        """
        permisos = cls.MATRIZ_PERMISOS.get(rol_nombre, {})

        matriz = {}
        for modulo in cls.DESCRIPCIONES_MODULOS:
            matriz[modulo] = {"info": cls.DESCRIPCIONES_MODULOS[modulo], "acciones": {}}

            for accion in [
                "crear",
                "leer",
                "editar",
                "eliminar",
                "validar",
                "aprobar",
                "confirmar_recepcion",
                "registrar_entrega",
                "cambiar_rol",
            ]:
                matriz[modulo]["acciones"][accion] = {
                    "permitido": accion in permisos.get(modulo, []),
                    "info": cls.DESCRIPCIONES_ACCIONES.get(accion, {}),
                }

        return matriz

    @classmethod
    def obtener_matriz_tabla_html(cls, rol_nombre: str) -> str:
        """
        Genera tabla HTML con matriz de permisos del usuario
        con checkboxes visibles
        """
        permisos = cls.MATRIZ_PERMISOS.get(rol_nombre, {})

        # Encabezados de acciones
        acciones = [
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

        html = '<table class="tabla-permisos" border="1" cellpadding="10">'

        # Encabezado
        html += "<thead><tr><th>Módulo</th>"
        for accion in acciones:
            info = cls.DESCRIPCIONES_ACCIONES.get(accion, {})
            html += f'<th>{info.get("icono", "")} {info.get("nombre", accion)}</th>'
        html += "</tr></thead>"

        # Cuerpo
        html += "<tbody>"
        for modulo, descripcion in cls.DESCRIPCIONES_MODULOS.items():
            modulo_permisos = permisos.get(modulo, [])
            html += f'<tr><td><strong>{descripcion["icono"]} {descripcion["nombre"]}</strong></td>'

            for accion in acciones:
                permitido = accion in modulo_permisos
                checkbox = "✓" if permitido else "-"
                estilo = (
                    "background-color: #d4edda;"
                    if permitido
                    else "background-color: #f8f9fa;"
                )
                html += f'<td style="{estilo}; text-align: center;"><strong>{checkbox}</strong></td>'

            html += "</tr>"
        html += "</tbody></table>"

        return html

    @classmethod
    def obtener_matriz_json(cls, rol_nombre: str) -> Dict:
        """
        Obtiene matriz en formato JSON limpio
        """
        permisos = cls.MATRIZ_PERMISOS.get(rol_nombre, {})

        acciones = [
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

        matriz = {}
        for modulo in cls.DESCRIPCIONES_MODULOS:
            modulo_permisos = permisos.get(modulo, [])
            matriz[modulo] = {
                "nombre": cls.DESCRIPCIONES_MODULOS[modulo]["nombre"],
                "icono": cls.DESCRIPCIONES_MODULOS[modulo]["icono"],
                "permisos": {accion: accion in modulo_permisos for accion in acciones},
            }

        return matriz

    @classmethod
    def tiene_permiso(cls, rol_nombre: str, modulo: str, accion: str) -> bool:
        """
        Verifica si un rol tiene permiso específico
        """
        permisos = cls.MATRIZ_PERMISOS.get(rol_nombre, {})
        return accion in permisos.get(modulo, [])

    @classmethod
    def obtener_permisos_modulo(cls, rol_nombre: str, modulo: str) -> List[str]:
        """
        Obtiene lista de permisos disponibles para un rol en un módulo específico
        """
        return cls.MATRIZ_PERMISOS.get(rol_nombre, {}).get(modulo, [])

    @classmethod
    def obtener_todos_roles(cls) -> List[str]:
        """
        Obtiene lista de todos los roles del sistema
        """
        return list(cls.MATRIZ_PERMISOS.keys())

    @classmethod
    def generar_reporte_permisos_completo(cls) -> Dict:
        """
        Genera reporte completo con matriz de todos los roles
        """
        reporte = {
            "fecha": str(__import__("datetime").datetime.now()),
            "total_roles": len(cls.MATRIZ_PERMISOS),
            "roles": {},
        }

        for rol in cls.obtener_todos_roles():
            matriz = cls.obtener_matriz_json(rol)
            total_permisos = sum(
                sum(1 for p in acciones.get("permisos", {}).values() if p)
                for acciones in matriz.values()
            )

            reporte["roles"][rol] = {
                "matriz": matriz,
                "total_permisos": total_permisos,
                "porcentaje": round(
                    (total_permisos / (6 * 9)) * 100, 2
                ),  # 6 módulos x 9 acciones
            }

        return reporte
