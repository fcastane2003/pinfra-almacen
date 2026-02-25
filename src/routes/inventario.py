"""
Rutas de inventario (ORM)
Se vuelve a implementar usando SQLAlchemy ORM; incluye defensas para atributos
que puedan faltar en objetos provenientes de la BD restaurada.
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from src.models.inventario import Producto
from src.models.inventario import UnidadMedida
from src.models.inventario import Marca, CategoriaProducto
from src.models.inventario import Lote
from src.models import db
from sqlalchemy import func

inventario_bp = Blueprint("inventario", __name__, url_prefix="/api/inventario")


def _producto_to_dict(p):
    try:
        marca = getattr(p, "marca", None)
        categoria = getattr(p, "categoria", None)
        unidad = getattr(p, "unidad", None)
        costo = None
        # soportar alias o nombre directo
        if hasattr(p, "costo_unitario"):
            costo = getattr(p, "costo_unitario")
        elif hasattr(p, "precio_unitario"):
            costo = getattr(p, "precio_unitario")
        else:
            costo = 0

        return {
            "id": p.id,
            "nombre": getattr(p, "nombre", None),
            "sku": getattr(p, "sku", None),
            "descripcion": getattr(p, "descripcion", None),
            "categoria": getattr(categoria, "nombre", None) if categoria else None,
            "categoria_id": getattr(p, "categoria_id", None),
            "marca": getattr(marca, "nombre", None) if marca else None,
            "marca_id": getattr(p, "marca_id", None),
            "unidad_medida": (
                getattr(unidad, "codigo", str(getattr(p, "unidad_id", None)))
                if unidad
                else (
                    str(getattr(p, "unidad_id", None))
                    if getattr(p, "unidad_id", None) is not None
                    else None
                )
            ),
            "stock_actual": float(
                getattr(p, "stock_actual", getattr(p, "cantidad_actual", 0) or 0)
            ),
            "stock_minimo": float(getattr(p, "stock_minimo", 0) or 0),
            "costo_unitario": float(costo or 0),
            "activo": bool(getattr(p, "activo", True)),
        }
    except Exception:
        # fallback mínimo
        return {"id": getattr(p, "id", None), "nombre": str(getattr(p, "nombre", ""))}


@inventario_bp.route("/productos", methods=["GET"])
@jwt_required()
def get_productos():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)
    try:
        pagination = Producto.query.order_by(Producto.sku).paginate(
            page=page, per_page=per_page, error_out=False
        )
        items = [_producto_to_dict(p) for p in pagination.items]
        return (
            jsonify(
                {
                    "data": items,
                    "total": pagination.total,
                    "pages": pagination.pages,
                    "current_page": pagination.page,
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@inventario_bp.route("/productos/<int:product_id>", methods=["GET"])
@jwt_required()
def get_producto(product_id):
    try:
        p = Producto.query.get(product_id)
        if not p:
            return jsonify({"error": "Producto no encontrado"}), 404
        return jsonify(_producto_to_dict(p)), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


def _lote_to_dict(l):
    try:
        return {
            "id": l.id,
            "codigo": getattr(l, "codigo", None),
            "producto_id": getattr(l, "producto_id", None),
            "cantidad": float(getattr(l, "cantidad", 0) or 0),
        }
    except Exception:
        return {"id": getattr(l, "id", None), "codigo": str(getattr(l, "codigo", ""))}


@inventario_bp.route("/lotes", methods=["GET"])
@jwt_required()
def get_lotes():
    try:
        producto_id = request.args.get("producto_id", type=int)
        query = Lote.query
        if producto_id:
            query = query.filter_by(producto_id=producto_id)
        items = [_lote_to_dict(x) for x in query.order_by(Lote.id).all()]
        return jsonify({"data": items, "total": len(items)}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@inventario_bp.route("/lotes/<int:lote_id>", methods=["GET"])
@jwt_required()
def get_lote(lote_id):
    try:
        l = Lote.query.get(lote_id)
        if not l:
            return jsonify({"error": "Lote no encontrado"}), 404
        return jsonify(_lote_to_dict(l)), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@inventario_bp.route("/categorias", methods=["GET"])
@jwt_required()
def get_categorias():
    try:
        items = [
            {"id": c.id, "nombre": getattr(c, "nombre", None)}
            for c in CategoriaProducto.query.order_by(CategoriaProducto.nombre).all()
        ]
        return jsonify({"data": items, "total": len(items)}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@inventario_bp.route("/estadisticas", methods=["GET"])
@jwt_required()
def get_estadisticas():
    try:
        total_productos = Producto.query.count()
        total_categorias = CategoriaProducto.query.count()
        try:
            stock_bajo = Producto.query.filter(
                Producto.stock_actual < Producto.stock_minimo
            ).count()
        except Exception:
            stock_bajo = 0

        # Calcular valor total: sumar stock_actual * costo_unitario (o precio_unitario)
        costo_attr = None
        if hasattr(Producto, "costo_unitario"):
            costo_attr = getattr(Producto, "costo_unitario")
        elif hasattr(Producto, "precio_unitario"):
            costo_attr = getattr(Producto, "precio_unitario")

        if costo_attr is not None:
            valor_total = (
                db.session.query(func.sum(Producto.stock_actual * costo_attr)).scalar()
                or 0
            )
        else:
            valor_total = 0

        return (
            jsonify(
                {
                    "total_productos": int(total_productos),
                    "total_categorias": int(total_categorias),
                    "stock_bajo": int(stock_bajo),
                    "valor_total": float(valor_total) if valor_total is not None else 0,
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500
