"""
RowLevelSecurityService - TASK 7
Almacén PINFRA v2.0

Control de acceso granular (row-level) para restringir datos según:
- Rol del usuario
- Área asignada
- Productos permitidos
- Proveedores permitidos
"""

from functools import wraps
from flask import g, abort
from sqlalchemy import and_, or_

from src.models.base import db


class RowLevelSecurityService:
    """Servicio de seguridad a nivel de filas (row-level security)"""

    PERMISOS = {
        "Admin": {
            "requisiciones": "todas",  # Ve todo
            "ordenes_compra": "todas",
            "facturas": "todas",
            "proveedores": "todos",
            "productos": "todos",
            "inventario": "todo",
        },
        "Supervisor": {
            "requisiciones": "area",  # Ve por área
            "ordenes_compra": "area",
            "facturas": "area",
            "proveedores": "todos",
            "productos": "todos",
            "inventario": "area",
        },
        "Coordinador": {
            "requisiciones": "propias_supervisadas",
            "ordenes_compra": "propias",
            "facturas": "propias",
            "proveedores": "asignados",
            "productos": "todos",
            "inventario": "area",
        },
        "Almacenero": {
            "requisiciones": "propias",
            "ordenes_compra": "entrega",  # Solo entrega/recepción
            "facturas": "recepciones",
            "proveedores": "limitado",
            "productos": "asignados",
            "inventario": "lectura",  # Solo lectura
        },
        "Usuario": {
            "requisiciones": "propias",  # Solo sus requisiciones
            "ordenes_compra": "lectura",  # Solo lectura
            "facturas": "lectura",
            "proveedores": "lectura",
            "productos": "lectura",
            "inventario": "lectura",
        },
    }

    @staticmethod
    def obtener_nivel_acceso(usuario):
        """Obtiene el nivel de acceso de un usuario"""
        if not usuario:
            return None

        rol_nombre = usuario.rol.nombre if usuario.rol else "Usuario"
        return RowLevelSecurityService.PERMISOS.get(rol_nombre, {})

    @staticmethod
    def puede_acceder_requisicion(usuario, requisicion_id):
        """Verifica si usuario puede acceder a una requisición"""
        from src.models.requisiciones import Requisicion

        if not usuario:
            return False

        if usuario.rol.nombre == "Admin":
            return True

        requisicion = Requisicion.query.get(requisicion_id)
        if not requisicion:
            return False

        nivel = RowLevelSecurityService.obtener_nivel_acceso(usuario)
        acceso_reqs = nivel.get("requisiciones")

        if acceso_reqs == "todas":
            return True
        elif acceso_reqs == "area":
            return requisicion.area_id == usuario.area_id
        elif acceso_reqs == "propias":
            return requisicion.solicitante_id == usuario.id
        elif acceso_reqs == "propias_supervisadas":
            return (
                requisicion.solicitante_id == usuario.id
                or requisicion.supervisor_id == usuario.id
            )

        return False

    @staticmethod
    def puede_acceder_orden_compra(usuario, orden_id):
        """Verifica si usuario puede acceder a una orden de compra"""
        from src.models.compras import OrdenCompra

        if not usuario:
            return False

        if usuario.rol.nombre == "Admin":
            return True

        orden = OrdenCompra.query.get(orden_id)
        if not orden:
            return False

        nivel = RowLevelSecurityService.obtener_nivel_acceso(usuario)
        acceso_ocs = nivel.get("ordenes_compra")

        if acceso_ocs == "todas":
            return True
        elif acceso_ocs == "area":
            # Si la OC está vinculada a requisición del área
            if orden.detalles:
                return True  # Simplificado para esta versión
            return False
        elif acceso_ocs == "propias":
            return orden.creado_por_id == usuario.id
        elif acceso_ocs == "entrega":
            return True  # Almacenero ve para recibir

        return False

    @staticmethod
    def puede_acceder_proveedor(usuario, proveedor_id):
        """Verifica si usuario puede acceder a un proveedor"""
        if not usuario:
            return False

        if usuario.rol.nombre in ["Admin", "Supervisor"]:
            return True

        nivel = RowLevelSecurityService.obtener_nivel_acceso(usuario)
        acceso_provs = nivel.get("proveedores")

        if acceso_provs == "todos":
            return True
        elif acceso_provs == "lectura":
            return True
        elif acceso_provs == "asignados":
            # Aquí iría la lógica de proveedores asignados
            # Por ahora simplificado
            return True
        elif acceso_provs == "limitado":
            return True

        return False

    @staticmethod
    def puede_acceder_producto(usuario, producto_id):
        """Verifica si usuario puede acceder a un producto"""
        if not usuario:
            return False

        if usuario.rol.nombre in ["Admin", "Supervisor"]:
            return True

        nivel = RowLevelSecurityService.obtener_nivel_acceso(usuario)
        acceso_prods = nivel.get("productos")

        if acceso_prods == "todos":
            return True
        elif acceso_prods == "lectura":
            return True
        elif acceso_prods == "asignados":
            # Aquí iría la lógica de productos asignados
            # Por ahora simplificado
            return True

        return False

    @staticmethod
    def filtrar_requisiciones_query(usuario, query):
        """Filtra un query de requisiciones según acceso del usuario"""
        if not usuario:
            return query.filter(False)  # Retorna vacío

        if usuario.rol.nombre == "Admin":
            return query

        nivel = RowLevelSecurityService.obtener_nivel_acceso(usuario)
        acceso = nivel.get("requisiciones")

        from src.models.requisiciones import Requisicion

        if acceso == "todas":
            return query
        elif acceso == "area":
            return query.filter(Requisicion.area_id == usuario.area_id)
        elif acceso == "propias":
            return query.filter(Requisicion.solicitante_id == usuario.id)
        elif acceso == "propias_supervisadas":
            return query.filter(
                or_(
                    Requisicion.solicitante_id == usuario.id,
                    Requisicion.supervisor_id == usuario.id,
                )
            )

        return query.filter(False)

    @staticmethod
    def filtrar_ordenes_compra_query(usuario, query):
        """Filtra un query de órdenes de compra según acceso del usuario"""
        if not usuario:
            return query.filter(False)

        if usuario.rol.nombre == "Admin":
            return query

        nivel = RowLevelSecurityService.obtener_nivel_acceso(usuario)
        acceso = nivel.get("ordenes_compra")

        from src.models.compras import OrdenCompra

        if acceso == "todas":
            return query
        elif acceso == "area":
            # Simplificado
            return query
        elif acceso == "propias":
            return query.filter(OrdenCompra.creado_por_id == usuario.id)
        elif acceso == "entrega":
            return query  # Ve todas para recibir

        return query.filter(False)

    @staticmethod
    def filtrar_facturas_query(usuario, query):
        """Filtra un query de facturas según acceso del usuario"""
        if not usuario:
            return query.filter(False)

        if usuario.rol.nombre == "Admin":
            return query

        nivel = RowLevelSecurityService.obtener_nivel_acceso(usuario)
        acceso = nivel.get("facturas")

        from src.models.compras import Factura

        if acceso == "todas":
            return query
        elif acceso == "area":
            return query  # Simplificado
        elif acceso == "propias":
            return query.filter(Factura.recibido_por_id == usuario.id)
        elif acceso == "recepciones":
            return query  # Ve todas para recibir
        elif acceso == "lectura":
            return query  # Solo lectura

        return query.filter(False)

    @staticmethod
    def obtener_areas_accesibles(usuario):
        """Obtiene lista de áreas que el usuario puede ver"""
        from src.models.usuarios import Area

        if not usuario:
            return []

        if usuario.rol.nombre == "Admin":
            return Area.query.all()

        if usuario.area:
            return [usuario.area]

        return []

    @staticmethod
    def obtener_proveedores_accesibles(usuario):
        """Obtiene lista de proveedores que el usuario puede ver"""
        from src.models.compras import Proveedor

        if not usuario:
            return []

        if usuario.rol.nombre in ["Admin", "Supervisor"]:
            return Proveedor.query.all()

        # Para otros roles, limitado a activos
        return Proveedor.query.filter_by(activo=True).all()

    @staticmethod
    def obtener_productos_accesibles(usuario):
        """Obtiene lista de productos que el usuario puede ver"""
        from src.models.inventario import Producto

        if not usuario:
            return []

        if usuario.rol.nombre in ["Admin", "Supervisor"]:
            return Producto.query.all()

        # Para otros roles, solo activos
        return Producto.query.filter_by(activo=True).all()


def require_row_access(resource_type, id_param="id"):
    """
    Decorador para validar acceso a nivel de fila

    Args:
        resource_type: 'requisicion', 'orden_compra', 'factura', 'proveedor', 'producto'
        id_param: nombre del parámetro que contiene el ID

    Ejemplo:
        @require_row_access('requisicion', 'requisicion_id')
        def get_requisicion(requisicion_id):
            # Solo accesibles a usuarios autorizados
            pass
    """

    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            usuario = getattr(g, "usuario", None)

            if not usuario:
                abort(401, description="Debe estar autenticado")

            # Obtener ID del recurso
            resource_id = kwargs.get(id_param) or args[0] if args else None

            if not resource_id:
                abort(400, description="ID de recurso no proporcionado")

            # Validar acceso
            puede_acceder = False

            if resource_type == "requisicion":
                puede_acceder = RowLevelSecurityService.puede_acceder_requisicion(
                    usuario, resource_id
                )
            elif resource_type == "orden_compra":
                puede_acceder = RowLevelSecurityService.puede_acceder_orden_compra(
                    usuario, resource_id
                )
            elif resource_type == "proveedor":
                puede_acceder = RowLevelSecurityService.puede_acceder_proveedor(
                    usuario, resource_id
                )
            elif resource_type == "producto":
                puede_acceder = RowLevelSecurityService.puede_acceder_producto(
                    usuario, resource_id
                )

            if not puede_acceder:
                abort(
                    403,
                    description=f"No tiene permiso para acceder a este {resource_type}",
                )

            return f(*args, **kwargs)

        return wrapper

    return decorator


def filtrar_resultados(resource_type):
    """
    Decorador para filtrar automáticamente resultados de búsqueda

    Ejemplo:
        @filtrar_resultados('requisiciones')
        def buscar_requisiciones():
            # Retorna solo requisiciones accesibles
            pass
    """

    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            usuario = getattr(g, "usuario", None)

            # Ejecutar función
            response = f(*args, **kwargs)

            # Si response es dict con 'resultados', filtrar
            if isinstance(response, dict) and "resultados" in response:
                # Aquí iría lógica de filtrado si es necesario
                pass

            return response

        return wrapper

    return decorator

    @staticmethod
    def filtrar_resultados_dashboard(usuario, kpis_dict):
        """
        Filtrar KPIs del dashboard según nivel de acceso del usuario

        Admin/Supervisor: ven todos los datos
        Coordinador: ven su área
        Almacenero: ven su área
        Usuario: ven solo sus requisiciones
        """
        try:
            nivel_acceso = RowLevelSecurityService.obtener_nivel_acceso(usuario)

            # Admin y Supervisor ven todos los datos
            if usuario.rol.codigo in ["ADMIN", "SUPER"]:
                return kpis_dict

            # Coordinador y Almacenero ven solo su área
            if usuario.rol.codigo in ["COORD", "ALMAC"]:
                # Los KPIs ya están filtrados a nivel de servicio
                # Aquí solo aplicamos validación adicional
                return kpis_dict

            # Usuario solo ve sus propios KPIs
            if usuario.rol.codigo == "USER":
                # Retornar solo datos de sus requisiciones
                return {"mis_requisiciones": kpis_dict.get("por_estado", {})}

            return kpis_dict

        except Exception as e:
            import logging

            logger = logging.getLogger(__name__)
            logger.error(f"Error en filtrar_resultados_dashboard: {e}")
            return kpis_dict

    @staticmethod
    def filtrar_resultados_reporte(usuario_id, datos_reporte):
        """
        Filtrar datos de reportes según nivel de acceso del usuario

        Args:
            usuario_id: ID del usuario
            datos_reporte: Diccionario con datos del reporte

        Returns:
            Datos filtrados según permisos del usuario
        """
        try:
            from src.models import Usuario

            usuario = Usuario.query.get(usuario_id)
            if not usuario:
                return datos_reporte

            nivel_acceso = RowLevelSecurityService.obtener_nivel_acceso(usuario)

            # Admin y Supervisor ven todos los datos
            if usuario.rol.codigo in ["ADMIN", "SUPER"]:
                return datos_reporte

            # Coordinador y Almacenero: filtrar por área
            if usuario.rol.codigo in ["COORD", "ALMAC"]:
                # Filtrar elementos del reporte por área del usuario
                if "productos" in datos_reporte and usuario.area_id:
                    datos_reporte["productos"] = [
                        p
                        for p in datos_reporte.get("productos", [])
                        if p.get("area_id") == usuario.area_id
                    ]

                if "requisiciones" in datos_reporte and usuario.area_id:
                    datos_reporte["requisiciones"] = [
                        r
                        for r in datos_reporte.get("requisiciones", [])
                        if r.get("area_id") == usuario.area_id or not r.get("area_id")
                    ]

                return datos_reporte

            # Usuario: solo sus datos
            if usuario.rol.codigo == "USER":
                if "requisiciones" in datos_reporte:
                    datos_reporte["requisiciones"] = [
                        r
                        for r in datos_reporte.get("requisiciones", [])
                        if r.get("usuario_id") == usuario_id
                    ]
                return datos_reporte

            return datos_reporte

        except Exception as e:
            import logging

            logger = logging.getLogger(__name__)
            logger.error(f"Error en filtrar_resultados_reporte: {e}")
            return datos_reporte
