"""
Rutas - Proveedores
Almacén PINFRA v2.0
"""

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from src.models import db
from src.models.compras import Proveedor
from sqlalchemy import or_

proveedores_bp = Blueprint("proveedores", __name__)


@proveedores_bp.route("/siguiente-codigo", methods=["GET"])
@jwt_required()
def get_siguiente_codigo():
    """Obtener el siguiente código de proveedor disponible"""
    try:
        # Buscar el último código con formato PROV-XXX
        proveedores = Proveedor.query.filter(Proveedor.codigo.like("PROV-%")).all()

        max_numero = 0
        for p in proveedores:
            try:
                # Extraer el número del código (PROV-001 -> 1)
                numero = int(p.codigo.replace("PROV-", ""))
                if numero > max_numero:
                    max_numero = numero
            except ValueError:
                continue

        # Generar siguiente código
        siguiente_numero = max_numero + 1
        siguiente_codigo = f"PROV-{siguiente_numero:03d}"

        return jsonify({"codigo": siguiente_codigo}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@proveedores_bp.route("/", methods=["GET"])
@jwt_required()
def get_proveedores():
    """Obtener lista de proveedores con paginación"""
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 10, type=int)
        search = request.args.get("search", "", type=str)

        query = Proveedor.query

        if search:
            query = query.filter(
                or_(
                    Proveedor.nombre.ilike(f"%{search}%"),
                    Proveedor.codigo.ilike(f"%{search}%"),
                    Proveedor.email.ilike(f"%{search}%"),
                )
            )

        pagination = query.paginate(page=page, per_page=per_page, error_out=False)

        return (
            jsonify(
                {
                    "data": [
                        {
                            "id": p.id,
                            "codigo": p.codigo,
                            "nombre": p.nombre,
                            "contacto": p.contacto,
                            "email": p.email,
                            "telefono": p.telefono,
                            "cuenta_bancaria": p.cuenta_bancaria,
                            "terminos_pago": p.terminos_pago,
                            "dias_entrega": p.dias_entrega,
                            "activo": p.activo,
                        }
                        for p in pagination.items
                    ],
                    "total": pagination.total,
                    "pages": pagination.pages,
                    "current_page": page,
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@proveedores_bp.route("/<int:id>", methods=["GET"])
@jwt_required()
def get_proveedor(id):
    """Obtener detalles de un proveedor específico"""
    try:
        proveedor = Proveedor.query.get(id)
        if not proveedor:
            return jsonify({"error": "Proveedor no encontrado"}), 404

        return (
            jsonify(
                {
                    "id": proveedor.id,
                    "codigo": proveedor.codigo,
                    "nombre": proveedor.nombre,
                    "contacto": proveedor.contacto,
                    "email": proveedor.email,
                    "telefono": proveedor.telefono,
                    "cuenta_bancaria": proveedor.cuenta_bancaria,
                    "terminos_pago": proveedor.terminos_pago,
                    "dias_entrega": proveedor.dias_entrega,
                    "activo": proveedor.activo,
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@proveedores_bp.route("/", methods=["POST"])
@jwt_required()
def create_proveedor():
    """Crear nuevo proveedor"""
    try:
        data = request.get_json()

        # Validar campos obligatorios
        if not data.get("codigo") or not data.get("nombre"):
            return jsonify({"error": "Código y nombre son obligatorios"}), 400

        # Verificar si el código ya existe
        proveedor_existente = Proveedor.query.filter_by(codigo=data["codigo"]).first()
        if proveedor_existente:
            return jsonify({"error": "El código del proveedor ya existe"}), 400

        proveedor = Proveedor(
            codigo=data.get("codigo"),
            nombre=data.get("nombre"),
            contacto=data.get("contacto", ""),
            email=data.get("email", ""),
            telefono=data.get("telefono", ""),
            cuenta_bancaria=data.get("cuenta_bancaria", ""),
            terminos_pago=data.get("terminos_pago", ""),
            dias_entrega=data.get("dias_entrega", 5),
            activo=data.get("activo", True),
        )

        db.session.add(proveedor)
        db.session.commit()

        return (
            jsonify(
                {
                    "id": proveedor.id,
                    "codigo": proveedor.codigo,
                    "mensaje": "Proveedor creado exitosamente",
                }
            ),
            201,
        )
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@proveedores_bp.route("/<int:id>", methods=["PUT"])
@jwt_required()
def update_proveedor(id):
    """Actualizar proveedor"""
    try:
        proveedor = Proveedor.query.get(id)
        if not proveedor:
            return jsonify({"error": "Proveedor no encontrado"}), 404

        data = request.get_json()

        # Validar código duplicado
        if data.get("codigo") and data["codigo"] != proveedor.codigo:
            proveedor_existente = Proveedor.query.filter_by(
                codigo=data["codigo"]
            ).first()
            if proveedor_existente:
                return jsonify({"error": "El código del proveedor ya existe"}), 400

        # Actualizar campos
        if "codigo" in data:
            proveedor.codigo = data["codigo"]
        if "nombre" in data:
            proveedor.nombre = data["nombre"]
        if "contacto" in data:
            proveedor.contacto = data["contacto"]
        if "email" in data:
            proveedor.email = data["email"]
        if "telefono" in data:
            proveedor.telefono = data["telefono"]
        if "cuenta_bancaria" in data:
            proveedor.cuenta_bancaria = data["cuenta_bancaria"]
        if "terminos_pago" in data:
            proveedor.terminos_pago = data["terminos_pago"]
        if "dias_entrega" in data:
            proveedor.dias_entrega = data["dias_entrega"]
        if "activo" in data:
            proveedor.activo = data["activo"]

        db.session.commit()
        return jsonify({"mensaje": "Proveedor actualizado exitosamente"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@proveedores_bp.route("/<int:id>", methods=["DELETE"])
@jwt_required()
def delete_proveedor(id):
    """Eliminar proveedor"""
    try:
        proveedor = Proveedor.query.get(id)
        if not proveedor:
            return jsonify({"error": "Proveedor no encontrado"}), 404

        # Verificar si tiene órdenes de compra
        if proveedor.ordenes_compra:
            return (
                jsonify(
                    {
                        "error": "No se puede eliminar proveedor con órdenes de compra activas"
                    }
                ),
                400,
            )

        db.session.delete(proveedor)
        db.session.commit()
        return jsonify({"mensaje": "Proveedor eliminado exitosamente"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
