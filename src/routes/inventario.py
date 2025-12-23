"""
API Routes para Módulo de Inventario
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from sqlalchemy import func, desc
from datetime import datetime, timedelta
from src.models import db
from src.models.inventario import Producto, CategoriaProducto, MovimientoInventario, Lote
from src.utils.auth_decorators import require_role, require_permission, require_auth

inventario_bp = Blueprint('inventario', __name__, url_prefix='/api/inventario')


@inventario_bp.route('/productos', methods=['GET'])
@jwt_required()
def get_productos():
    """Obtener lista de productos con paginación"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        categoria_id = request.args.get('categoria_id', None, type=int)
        
        query = Producto.query
        
        if categoria_id:
            query = query.filter_by(categoria_id=categoria_id)
        
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        
        productos = [{
            'id': p.id,
            'nombre': p.nombre,
            'sku': p.sku,
            'descripcion': p.descripcion,
            'categoria': p.categoria.nombre if p.categoria else None,
            'categoria_id': p.categoria_id,
            'marca': p.marca.nombre if p.marca else None,
            'unidad_medida': p.unidad_medida.codigo if p.unidad_medida else 'Un',
            'stock_actual': float(p.stock_actual),
            'stock_minimo': float(p.stock_minimo),
            'costo_unitario': float(p.costo_unitario) if p.costo_unitario else 0.0,
            'activo': p.activo
        } for p in pagination.items]
        
        return jsonify({
            'data': productos,
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@inventario_bp.route('/productos/<int:id>', methods=['GET'])
@jwt_required()
def get_producto(id):
    """Obtener detalle de un producto"""
    try:
        producto = Producto.query.get(id)
        if not producto:
            return jsonify({'error': 'Producto no encontrado'}), 404
        
        return jsonify({
            'id': producto.id,
            'nombre': producto.nombre,
            'sku': producto.sku,
            'descripcion': producto.descripcion,
            'categoria': producto.categoria.nombre if producto.categoria else None,
            'categoria_id': producto.categoria_id,
            'marca': producto.marca.nombre if producto.marca else None,
            'stock_actual': float(producto.stock_actual),
            'stock_minimo': float(producto.stock_minimo),
            'costo_unitario': float(producto.costo_unitario) if producto.costo_unitario else 0.0,
            'activo': producto.activo
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@inventario_bp.route('/productos', methods=['POST'])
@require_role('Administrador', 'Supervisor')
def create_producto():
    """Crear nuevo producto"""
    try:
        data = request.get_json()
        
        # Validar SKU único
        if Producto.query.filter_by(sku=data.get('sku')).first():
            return jsonify({'error': 'El SKU de producto ya existe'}), 409
        
        producto = Producto(
            nombre=data.get('nombre'),
            sku=data.get('sku'),
            descripcion=data.get('descripcion', ''),
            categoria_id=data.get('categoria_id'),
            marca_id=data.get('marca_id'),
            stock_actual=data.get('stock_actual', 0),
            stock_minimo=data.get('stock_minimo', 0),
            costo_unitario=data.get('costo_unitario', 0)
        )
        
        db.session.add(producto)
        db.session.commit()
        
        return jsonify({'id': producto.id, 'mensaje': 'Producto creado'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@inventario_bp.route('/productos/<int:id>', methods=['PUT'])
@require_role('Administrador', 'Supervisor')
def update_producto(id):
    """Actualizar producto"""
    try:
        producto = Producto.query.get(id)
        if not producto:
            return jsonify({'error': 'Producto no encontrado'}), 404
        
        data = request.get_json()
        
        if 'nombre' in data:
            producto.nombre = data['nombre']
        if 'descripcion' in data:
            producto.descripcion = data['descripcion']
        if 'categoria_id' in data:
            producto.categoria_id = data['categoria_id'] if data['categoria_id'] else None
        if 'stock_actual' in data:
            producto.stock_actual = data['stock_actual']
        if 'stock_minimo' in data:
            producto.stock_minimo = data['stock_minimo']
        if 'costo_unitario' in data:
            producto.costo_unitario = data['costo_unitario']
        
        db.session.commit()
        return jsonify({'mensaje': 'Producto actualizado'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@inventario_bp.route('/productos/<int:id>', methods=['DELETE'])
@require_role('Administrador', 'Supervisor')
def delete_producto(id):
    """Eliminar producto"""
    try:
        producto = Producto.query.get(id)
        if not producto:
            return jsonify({'error': 'Producto no encontrado'}), 404
        
        db.session.delete(producto)
        db.session.commit()
        return jsonify({'mensaje': 'Producto eliminado'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@inventario_bp.route('/estadisticas', methods=['GET'])
@jwt_required()
def get_estadisticas():
    """Obtener estadísticas del inventario"""
    try:
        from sqlalchemy import func
        
        total_productos = Producto.query.count()
        stock_bajo = Producto.query.filter(
            Producto.stock_actual <= Producto.stock_minimo
        ).count()
        total_categorias = CategoriaProducto.query.count()
        
        # Calcular valor total del inventario
        valor_total_result = db.session.query(
            func.sum(Producto.stock_actual * Producto.costo_unitario)
        ).scalar()
        valor_total = float(valor_total_result) if valor_total_result else 0.0
        
        return jsonify({
            'total_productos': total_productos,
            'stock_bajo': stock_bajo,
            'valor_total': valor_total,
            'total_categorias': total_categorias
        }), 200
    except Exception as e:
        return jsonify({'error': 'Error: ' + str(e)}, 500)


@inventario_bp.route('/categorias', methods=['GET'])
@jwt_required()
def get_categorias():
    """Obtener lista de categorías"""
    try:
        categorias = CategoriaProducto.query.all()
        return jsonify({
            'data': [{'id': c.id, 'nombre': c.nombre} for c in categorias]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
