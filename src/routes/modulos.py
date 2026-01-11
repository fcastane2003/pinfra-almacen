"""
Rutas de módulos principales
Almacén PINFRA v2.0
"""

from flask import Blueprint, render_template
from src.utils.auth_decorators import jwt_required_flexible

modulos_bp = Blueprint("modulos", __name__)


@modulos_bp.route("/inventario")
@jwt_required_flexible()
def inventario():
    """Página del módulo de inventario"""
    return render_template("modules/inventario.html")


@modulos_bp.route("/requisiciones")
@jwt_required_flexible()
def requisiciones():
    """Página del módulo de requisiciones - Listado con estados y acciones"""
    return render_template("modules/requisiciones.html")


@modulos_bp.route("/requisiciones/nueva")
@jwt_required_flexible()
def requisiciones_nueva():
    """Página de captura de nueva requisición"""
    return render_template("modules/captura_requisiciones.html")


@modulos_bp.route("/compras")
@jwt_required_flexible()
def compras():
    """Página del módulo de compras - v2.0"""
    return render_template("modules/compras_v2.html")


@modulos_bp.route("/proveedores")
@jwt_required_flexible()
def proveedores():
    """Página del módulo de proveedores"""
    return render_template("modules/proveedores.html")


@modulos_bp.route("/reportes")
@jwt_required_flexible()
def reportes():
    """Página del módulo de reportes"""
    return render_template("modules/reportes.html")


@modulos_bp.route("/usuarios")
@jwt_required_flexible()
def usuarios():
    """Página del módulo de usuarios"""
    return render_template("modules/usuarios.html")


@modulos_bp.route("/permisos")
@jwt_required_flexible()
def permisos():
    """Página del módulo de gestión de permisos"""
    return render_template("modules/permisos-mejorado.html")


@modulos_bp.route("/configuracion")
@jwt_required_flexible()
def configuracion():
    """Página del módulo de configuración"""
    return render_template("modules/configuracion.html")


@modulos_bp.route("/ia")
@jwt_required_flexible()
def ia():
    """Página del módulo de inteligencia artificial"""
    return render_template("modules/ia.html")


@modulos_bp.route("/alertas-recomendaciones")
@jwt_required_flexible()
def alertas_recomendaciones():
    """Página del módulo de alertas y recomendaciones"""
    return render_template("modules/alertas_recomendaciones.html")


@modulos_bp.route("/captura-requisiciones")
@jwt_required_flexible()
def captura_requisiciones():
    """Módulo de captura de requisiciones - Producción"""
    return render_template("modules/captura_requisiciones.html")
