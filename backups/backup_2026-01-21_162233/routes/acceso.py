"""
Rutas de Control de Acceso - TASK 7
Almacén PINFRA v2.0

Endpoints:
- GET /api/acceso/permisos/<usuario_id> - Obtener permisos del usuario
- GET /api/acceso/areas-accesibles - Obtener áreas accesibles
- GET /api/acceso/productos-accesibles - Obtener productos accesibles
- GET /api/acceso/proveedores-accesibles - Obtener proveedores accesibles
- GET /api/acceso/validar/<tipo>/<id> - Validar acceso a recurso
"""

from flask import Blueprint, request, jsonify, g
from flask_restful import Api, Resource, abort
from functools import wraps
from flask_jwt_extended import jwt_required

from src.services.row_level_security_service import (
    RowLevelSecurityService,
    require_row_access,
)

# Crear blueprint
acceso_bp = Blueprint("acceso", __name__, url_prefix="/api/acceso")
api = Api(acceso_bp)


class PermisosUsuario(Resource):
    """Obtener permisos de un usuario"""

    @jwt_required()
    def get(self, usuario_id=None):
        """Obtiene los permisos de un usuario específico"""
        try:
            usuario = g.usuario

            # Solo Admin y el usuario mismo pueden ver permisos detallados
            if usuario.rol.nombre != "Admin" and usuario.id != usuario_id:
                abort(
                    403,
                    description="No tiene permiso para ver permisos de otros usuarios",
                )

            usuario_objetivo = usuario if usuario_id is None else None

            if usuario_id:
                from src.models.usuarios import Usuario

                usuario_objetivo = Usuario.query.get(usuario_id)
                if not usuario_objetivo:
                    abort(404, description="Usuario no encontrado")

            nivel_acceso = RowLevelSecurityService.obtener_nivel_acceso(
                usuario_objetivo
            )

            return {
                "success": True,
                "usuario_id": usuario_objetivo.id,
                "usuario_nombre": usuario_objetivo.nombre,
                "rol": usuario_objetivo.rol.nombre,
                "area": usuario_objetivo.area.nombre if usuario_objetivo.area else None,
                "permisos": nivel_acceso,
            }, 200

        except Exception as e:
            return {"success": False, "error": str(e)}, 500


class AreasAccesibles(Resource):
    """Obtener áreas accesibles para el usuario"""

    @jwt_required()
    def get(self):
        """Obtiene áreas que el usuario puede acceder"""
        try:
            usuario = g.usuario
            areas = RowLevelSecurityService.obtener_areas_accesibles(usuario)

            return {
                "success": True,
                "total": len(areas),
                "areas": [
                    {
                        "id": area.id,
                        "nombre": area.nombre,
                        "descripcion": area.descripcion,
                    }
                    for area in areas
                ],
            }, 200

        except Exception as e:
            return {"success": False, "error": str(e)}, 500


class ProductosAccesibles(Resource):
    """Obtener productos accesibles para el usuario"""

    @jwt_required()
    def get(self):
        """Obtiene productos que el usuario puede acceder"""
        try:
            usuario = g.usuario
            productos = RowLevelSecurityService.obtener_productos_accesibles(usuario)

            return {
                "success": True,
                "total": len(productos),
                "productos": [
                    {
                        "id": prod.id,
                        "nombre": prod.nombre,
                        "codigo": prod.codigo,
                        "categoria": prod.categoria.nombre if prod.categoria else None,
                    }
                    for prod in productos
                ],
            }, 200

        except Exception as e:
            return {"success": False, "error": str(e)}, 500


class ProveedoresAccesibles(Resource):
    """Obtener proveedores accesibles para el usuario"""

    @jwt_required()
    def get(self):
        """Obtiene proveedores que el usuario puede acceder"""
        try:
            usuario = g.usuario
            proveedores = RowLevelSecurityService.obtener_proveedores_accesibles(
                usuario
            )

            return {
                "success": True,
                "total": len(proveedores),
                "proveedores": [
                    {
                        "id": prov.id,
                        "nombre": prov.nombre,
                        "codigo": prov.codigo,
                        "contacto": prov.contacto,
                        "activo": prov.activo,
                    }
                    for prov in proveedores
                ],
            }, 200

        except Exception as e:
            return {"success": False, "error": str(e)}, 500


class ValidarAccesoRecurso(Resource):
    """Validar si usuario tiene acceso a un recurso específico"""

    @jwt_required()
    def get(self, tipo, recurso_id):
        """Valida acceso a un recurso"""
        try:
            usuario = g.usuario

            puede_acceder = False

            if tipo == "requisicion":
                puede_acceder = RowLevelSecurityService.puede_acceder_requisicion(
                    usuario, recurso_id
                )
            elif tipo == "orden_compra":
                puede_acceder = RowLevelSecurityService.puede_acceder_orden_compra(
                    usuario, recurso_id
                )
            elif tipo == "proveedor":
                puede_acceder = RowLevelSecurityService.puede_acceder_proveedor(
                    usuario, recurso_id
                )
            elif tipo == "producto":
                puede_acceder = RowLevelSecurityService.puede_acceder_producto(
                    usuario, recurso_id
                )
            else:
                return {
                    "success": False,
                    "error": f"Tipo de recurso no válido: {tipo}",
                }, 400

            return {
                "success": True,
                "tipo_recurso": tipo,
                "recurso_id": recurso_id,
                "usuario_id": usuario.id,
                "puede_acceder": puede_acceder,
            }, 200

        except Exception as e:
            return {"success": False, "error": str(e)}, 500


class EstadisticasAcceso(Resource):
    """Estadísticas de acceso del usuario"""

    @jwt_required()
    def get(self):
        """Obtiene estadísticas de acceso del usuario actual"""
        try:
            usuario = g.usuario
            nivel = RowLevelSecurityService.obtener_nivel_acceso(usuario)

            # Contar recursos accesibles
            from src.models.requisiciones import Requisicion
            from src.models.compras import OrdenCompra, Factura

            req_query = RowLevelSecurityService.filtrar_requisiciones_query(
                usuario, Requisicion.query
            )
            oc_query = RowLevelSecurityService.filtrar_ordenes_compra_query(
                usuario, OrdenCompra.query
            )
            fact_query = RowLevelSecurityService.filtrar_facturas_query(
                usuario, Factura.query
            )

            return {
                "success": True,
                "usuario": usuario.nombre,
                "rol": usuario.rol.nombre,
                "area": usuario.area.nombre if usuario.area else None,
                "estadisticas": {
                    "requisiciones_accesibles": req_query.count(),
                    "ordenes_compra_accesibles": oc_query.count(),
                    "facturas_accesibles": fact_query.count(),
                    "areas_accesibles": len(
                        RowLevelSecurityService.obtener_areas_accesibles(usuario)
                    ),
                    "productos_accesibles": len(
                        RowLevelSecurityService.obtener_productos_accesibles(usuario)
                    ),
                    "proveedores_accesibles": len(
                        RowLevelSecurityService.obtener_proveedores_accesibles(usuario)
                    ),
                },
                "nivel_acceso": nivel,
            }, 200

        except Exception as e:
            return {"success": False, "error": str(e)}, 500


# Registrar recursos
api.add_resource(
    PermisosUsuario,
    "/permisos",
    "/permisos/<int:usuario_id>",
    endpoint="permisos_usuario",
)

api.add_resource(AreasAccesibles, "/areas-accesibles", endpoint="areas_accesibles")

api.add_resource(
    ProductosAccesibles, "/productos-accesibles", endpoint="productos_accesibles"
)

api.add_resource(
    ProveedoresAccesibles, "/proveedores-accesibles", endpoint="proveedores_accesibles"
)

api.add_resource(
    ValidarAccesoRecurso,
    "/validar/<string:tipo>/<int:recurso_id>",
    endpoint="validar_acceso",
)

api.add_resource(EstadisticasAcceso, "/estadisticas", endpoint="estadisticas_acceso")
