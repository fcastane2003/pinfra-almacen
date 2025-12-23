"""
API Routes para Módulo de Compras
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from src.models import db
from src.models.compras import OrdenCompra, OrdenCompraDetalle, Proveedor, Factura
from src.models.inventario import Producto
from src.utils.auth_decorators import require_role, require_permission, require_auth
from sqlalchemy import func

compras_old_bp = Blueprint('compras', __name__, url_prefix='/api/compras')


@compras_old_bp.route('/ordenes', methods=['GET'])
@jwt_required()
def get_ordenes():
    """Obtener lista de órdenes de compra"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        estado = request.args.get('estado', None, type=str)
        incluir_detalles = request.args.get('detalles', 'false').lower() == 'true'
        
        query = OrdenCompra.query
        if estado:
            query = query.filter_by(estado=estado)
        
        pagination = query.order_by(OrdenCompra.fecha_creacion.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        data = []
        for o in pagination.items:
            item = {
                'id': o.id,
                'numero': o.numero,
                'proveedor': o.proveedor.nombre if o.proveedor else None,
                'fecha': o.fecha_creacion.strftime('%d/%m/%Y') if o.fecha_creacion else '',
                'estado': o.estado,
                'total': float(o.total) if o.total else 0.0
            }
            
            # Incluir detalles si se solicitan
            if incluir_detalles:
                item['detalles'] = [{
                    'id': d.id,
                    'producto_id': d.producto_id,
                    'cantidad': float(d.cantidad) if d.cantidad else 0,
                    'costo_unitario': float(d.costo_unitario) if d.costo_unitario else 0,
                    'precio_unitario': float(d.costo_unitario) if d.costo_unitario else 0
                } for d in o.detalles]
            
            data.append(item)
        
        return jsonify({
            'data': data,
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@compras_old_bp.route('/ordenes/<int:id>', methods=['GET'])
@jwt_required()
def get_orden(id):
    """Obtener detalles de una orden"""
    try:
        orden = OrdenCompra.query.get(id)
        if not orden:
            return jsonify({'error': 'Orden no encontrada'}), 404
        
        return jsonify({
            'id': orden.id,
            'numero': orden.numero,
            'proveedor': orden.proveedor.nombre if orden.proveedor else None,
            'proveedor_id': orden.proveedor_id,
            'fecha': orden.fecha_creacion.isoformat() if orden.fecha_creacion else '',
            'estado': orden.estado,
            'total': float(orden.total) if orden.total else 0.0,
            'detalles': [{
                'id': d.id,
                'producto_id': d.producto_id,
                'producto': d.producto.nombre if d.producto else None,
                'cantidad': float(d.cantidad) if d.cantidad else 0,
                'costo_unitario': float(d.costo_unitario) if d.costo_unitario else 0
            } for d in orden.detalles]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@compras_old_bp.route('/ordenes', methods=['POST'])
@require_role('Admin', 'Comprador', 'Supervisor')
def create_orden():
    """Crear nueva orden de compra"""
    try:
        data = request.get_json()
        
        # Generar número de orden con formato 1-OC/manual
        numero_manual = data.get('numero_manual', '')
        next_id = (OrdenCompra.query.order_by(OrdenCompra.id.desc()).first().id or 0) + 1
        numero = f"{next_id}-OC/{numero_manual}"
        
        total = sum(float(item.get('cantidad', 0)) * float(item.get('costo_unitario', 0)) 
                   for item in data.get('detalles', []))
        
        orden = OrdenCompra(
            numero=numero,
            proveedor_id=data.get('proveedor_id'),
            estado='Pendiente',
            total=total,
            fecha_creacion=datetime.now().date(),
            creado_por_id=data.get('creado_por_id', 1)
        )
        
        db.session.add(orden)
        db.session.flush()
        
        # Agregar detalles
        for detalle in data.get('detalles', []):
            od = OrdenCompraDetalle(
                orden_compra_id=orden.id,
                producto_id=detalle.get('producto_id'),
                cantidad=detalle.get('cantidad', 1),
                costo_unitario=detalle.get('precio_unitario', 0)
            )
            db.session.add(od)
        
        db.session.commit()
        return jsonify({'id': orden.id, 'numero': numero}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@compras_old_bp.route('/ordenes/<int:id>', methods=['PUT'])
@require_role('Admin', 'Comprador', 'Supervisor')
def update_orden(id):
    """Actualizar orden de compra"""
    try:
        orden = OrdenCompra.query.get(id)
        if not orden:
            return jsonify({'error': 'Orden no encontrada'}), 404
        
        data = request.get_json()
        if 'estado' in data:
            orden.estado = data['estado']
        
        db.session.commit()
        return jsonify({'mensaje': 'Actualizado'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@compras_old_bp.route('/ordenes/<int:id>', methods=['DELETE'])
@require_role('Admin', 'Supervisor')
def delete_orden(id):
    """Eliminar orden de compra"""
    try:
        orden = OrdenCompra.query.get(id)
        if not orden:
            return jsonify({'error': 'Orden no encontrada'}), 404
        
        # Eliminar detalles asociados
        DetalleOrden.query.filter_by(orden_id=id).delete()
        
        db.session.delete(orden)
        db.session.commit()
        return jsonify({'mensaje': 'Eliminado'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@compras_old_bp.route('/ordenes/<int:id>/recibir', methods=['POST'])
@jwt_required()
def recibir_orden(id):
    """Marcar orden como recibida"""
    try:
        orden = OrdenCompra.query.get(id)
        if not orden:
            return jsonify({'error': 'Orden no encontrada'}), 404
        
        orden.estado = 'Recibido'
        db.session.commit()
        return jsonify({'mensaje': 'Recibido'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@compras_old_bp.route('/estadisticas', methods=['GET'])
@jwt_required()
def get_estadisticas():
    """Obtener estadísticas de compras"""
    try:
        total_ordenes = OrdenCompra.query.count()
        pendientes = OrdenCompra.query.filter_by(estado='Pendiente').count()
        recibidas = OrdenCompra.query.filter_by(estado='Recibido').count()
        total_gastado = db.session.query(func.sum(OrdenCompra.total)).scalar() or 0
        
        return jsonify({
            'total_ordenes': total_ordenes,
            'pendientes': pendientes,
            'recibidas': recibidas,
            'total_gastado': float(total_gastado)
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@compras_old_bp.route('/proveedores', methods=['GET'])
@jwt_required()
def get_proveedores():
    """Obtener lista de proveedores activos"""
    try:
        proveedores = Proveedor.query.filter_by(activo=True).all()
        return jsonify({
            'data': [{
                'id': p.id,
                'codigo': p.codigo,
                'nombre': p.nombre,
                'contacto': p.contacto,
                'telefono': p.telefono,
                'email': p.email,
                'activo': p.activo
            } for p in proveedores]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ==================== FACTURAS ====================

@compras_old_bp.route('/facturas', methods=['GET'])
@jwt_required()
def get_facturas():
    """Obtener lista de facturas"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        pagination = Factura.query.order_by(Factura.fecha_factura.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'data': [{
                'id': f.id,
                'numero_factura': f.numero_factura,
                'proveedor': f.proveedor.nombre if f.proveedor else None,
                'fecha': f.fecha_factura.strftime('%d/%m/%Y') if f.fecha_factura else '',
                'estado': f.estado,
                'total': float(f.total) if f.total else 0.0
            } for f in pagination.items],
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@compras_old_bp.route('/facturas/<int:id>', methods=['GET'])
@jwt_required()
def get_factura(id):
    """Obtener detalles de una factura"""
    try:
        factura = Factura.query.get(id)
        if not factura:
            return jsonify({'error': 'Factura no encontrada'}), 404
        
        return jsonify({
            'id': factura.id,
            'numero_factura': factura.numero_factura,
            'numero_serie': factura.numero_serie,
            'proveedor_id': factura.proveedor_id,
            'proveedor': factura.proveedor.nombre if factura.proveedor else None,
            'orden_compra_id': factura.orden_compra_id,
            'fecha_factura': factura.fecha_factura.isoformat() if factura.fecha_factura else '',
            'fecha_recepcion': factura.fecha_recepcion.isoformat() if factura.fecha_recepcion else '',
            'total': float(factura.total) if factura.total else 0.0,
            'estado': factura.estado,
            'observaciones': factura.observaciones or ''
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@compras_old_bp.route('/facturas', methods=['POST'])
@require_role('Admin', 'Comprador', 'Almacenero', 'Supervisor')
def create_factura():
    """Crear nueva factura"""
    try:
        from src.models.inventario import Lote, MovimientoInventario
        data = request.get_json()
        
        # Generar número de factura
        last_fac = Factura.query.order_by(Factura.id.desc()).first()
        next_id = (last_fac.id + 1) if last_fac else 1
        numero_factura = f"1-FAC/{data.get('numero_manual', next_id)}"
        
        factura = Factura(
            numero_factura=numero_factura,
            numero_serie=data.get('numero_serie', ''),
            proveedor_id=data.get('proveedor_id'),
            orden_compra_id=data.get('orden_compra_id'),
            fecha_factura=datetime.now().date(),
            fecha_recepcion=data.get('fecha_recepcion', datetime.now().date()),
            total=data.get('total', 0),
            estado='Recibida',
            observaciones=data.get('observaciones', '')
        )
        
        db.session.add(factura)
        db.session.flush()
        
        # Crear movimientos de inventario (ENTRADA) automáticamente
        for detalle in data.get('detalles', []):
            producto_id = detalle.get('producto_id')
            cantidad = detalle.get('cantidad', 0)
            costo_unitario = detalle.get('precio_unitario', 0)
            
            # Crear lote PEPS
            lote = Lote(
                codigo_lote=f"LOTE-{factura.id}-{producto_id}",
                producto_id=producto_id,
                cantidad_inicial=cantidad,
                cantidad_disponible=cantidad,
                costo_unitario=costo_unitario,
                fecha_entrada=datetime.now().date(),
                origen='factura',
                referencia_id=factura.id,
                creado_por_id=data.get('usuario_id', 1)
            )
            db.session.add(lote)
            db.session.flush()
            
            # Registrar movimiento de entrada
            movimiento = MovimientoInventario(
                tipo='ENTRADA',
                producto_id=producto_id,
                lote_id=lote.id,
                cantidad=cantidad,
                costo_unitario=costo_unitario,
                referencia_tipo='factura',
                referencia_id=factura.id,
                usuario_id=data.get('usuario_id', 1),
                observaciones=f"Entrada por Factura {numero_factura}"
            )
            db.session.add(movimiento)
            
            # Actualizar stock del producto
            producto = Producto.query.get(producto_id)
            if producto:
                producto.stock_actual = float(producto.stock_actual or 0) + cantidad
        
        db.session.commit()
        return jsonify({'id': factura.id, 'numero_factura': numero_factura}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@compras_old_bp.route('/facturas/<int:id>', methods=['PUT'])
@jwt_required()
def update_factura(id):
    """Actualizar factura"""
    try:
        factura = Factura.query.get(id)
        if not factura:
            return jsonify({'error': 'Factura no encontrada'}), 404
        
        data = request.get_json()
        
        if 'estado' in data:
            factura.estado = data['estado']
        if 'observaciones' in data:
            factura.observaciones = data['observaciones']
        
        db.session.commit()
        return jsonify({'mensaje': 'Actualizado'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@compras_old_bp.route('/facturas/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_factura(id):
    """Eliminar factura"""
    try:
        factura = Factura.query.get(id)
        if not factura:
            return jsonify({'error': 'Factura no encontrada'}), 404
        
        db.session.delete(factura)
        db.session.commit()
        return jsonify({'mensaje': 'Eliminado'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ============================================================
# ENDPOINTS PARA EVIDENCIAS (IMÁGENES)
# ============================================================

import os
from flask import send_file, current_app
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'webp'}
UPLOAD_FOLDER = 'uploads/evidencias'

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@compras_old_bp.route('/ordenes/<int:id>/evidencias', methods=['POST'])
@jwt_required()
def subir_evidencia_orden(id):
    """Subir imagen de evidencia para una Orden de Compra"""
    try:
        orden = OrdenCompra.query.get(id)
        if not orden:
            return jsonify({'error': 'Orden no encontrada'}), 404
        
        if 'archivo' not in request.files:
            return jsonify({'error': 'No se envió ningún archivo'}), 400
        
        archivo = request.files['archivo']
        if archivo.filename == '':
            return jsonify({'error': 'No se seleccionó ningún archivo'}), 400
        
        if archivo and allowed_file(archivo.filename):
            # Crear carpeta si no existe
            carpeta_orden = os.path.join(UPLOAD_FOLDER, 'ordenes', str(id))
            os.makedirs(carpeta_orden, exist_ok=True)
            
            # Generar nombre único
            extension = archivo.filename.rsplit('.', 1)[1].lower()
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            nombre_archivo = f'OC_{orden.numero}_{timestamp}.{extension}'
            nombre_seguro = secure_filename(nombre_archivo)
            
            # Guardar archivo
            ruta_completa = os.path.join(carpeta_orden, nombre_seguro)
            archivo.save(ruta_completa)
            
            # Actualizar ruta en la orden (guardar múltiples separadas por |)
            if orden.evidencia_orden_ruta:
                orden.evidencia_orden_ruta = orden.evidencia_orden_ruta + '|' + ruta_completa
            else:
                orden.evidencia_orden_ruta = ruta_completa
            
            db.session.commit()
            
            return jsonify({
                'mensaje': 'Evidencia subida correctamente',
                'archivo': nombre_seguro,
                'ruta': ruta_completa
            }), 200
        else:
            return jsonify({'error': 'Tipo de archivo no permitido. Use: ' + ', '.join(ALLOWED_EXTENSIONS)}), 400
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@compras_old_bp.route('/ordenes/<int:id>/evidencias', methods=['GET'])
@jwt_required()
def get_evidencias_orden(id):
    """Obtener lista de evidencias de una Orden de Compra"""
    try:
        orden = OrdenCompra.query.get(id)
        if not orden:
            return jsonify({'error': 'Orden no encontrada'}), 404
        
        evidencias = []
        if orden.evidencia_orden_ruta:
            rutas = orden.evidencia_orden_ruta.split('|')
            for i, ruta in enumerate(rutas):
                if os.path.exists(ruta):
                    nombre = os.path.basename(ruta)
                    evidencias.append({
                        'id': i + 1,
                        'nombre': nombre,
                        'ruta': ruta,
                        'tipo': 'orden',
                        'url': f'/api/compras/evidencia/ver?ruta={ruta}'
                    })
        
        return jsonify({
            'orden_id': id,
            'numero': orden.numero,
            'evidencias': evidencias,
            'total': len(evidencias)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@compras_old_bp.route('/facturas/<int:id>/evidencias', methods=['POST'])
@jwt_required()
def subir_evidencia_factura(id):
    """Subir imagen de evidencia para una Factura"""
    try:
        factura = Factura.query.get(id)
        if not factura:
            return jsonify({'error': 'Factura no encontrada'}), 404
        
        if 'archivo' not in request.files:
            return jsonify({'error': 'No se envió ningún archivo'}), 400
        
        archivo = request.files['archivo']
        if archivo.filename == '':
            return jsonify({'error': 'No se seleccionó ningún archivo'}), 400
        
        if archivo and allowed_file(archivo.filename):
            # Crear carpeta si no existe
            carpeta_factura = os.path.join(UPLOAD_FOLDER, 'facturas', str(id))
            os.makedirs(carpeta_factura, exist_ok=True)
            
            # Generar nombre único
            extension = archivo.filename.rsplit('.', 1)[1].lower()
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            nombre_archivo = f'FAC_{factura.numero_factura}_{timestamp}.{extension}'
            nombre_seguro = secure_filename(nombre_archivo)
            
            # Guardar archivo
            ruta_completa = os.path.join(carpeta_factura, nombre_seguro)
            archivo.save(ruta_completa)
            
            # Actualizar ruta en la factura (guardar múltiples separadas por |)
            if factura.evidencia_factura_ruta:
                factura.evidencia_factura_ruta = factura.evidencia_factura_ruta + '|' + ruta_completa
            else:
                factura.evidencia_factura_ruta = ruta_completa
            
            db.session.commit()
            
            return jsonify({
                'mensaje': 'Evidencia subida correctamente',
                'archivo': nombre_seguro,
                'ruta': ruta_completa
            }), 200
        else:
            return jsonify({'error': 'Tipo de archivo no permitido. Use: ' + ', '.join(ALLOWED_EXTENSIONS)}), 400
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@compras_old_bp.route('/facturas/<int:id>/evidencias', methods=['GET'])
@jwt_required()
def get_evidencias_factura(id):
    """Obtener lista de evidencias de una Factura"""
    try:
        factura = Factura.query.get(id)
        if not factura:
            return jsonify({'error': 'Factura no encontrada'}), 404
        
        evidencias = []
        if factura.evidencia_factura_ruta:
            rutas = factura.evidencia_factura_ruta.split('|')
            for i, ruta in enumerate(rutas):
                if os.path.exists(ruta):
                    nombre = os.path.basename(ruta)
                    evidencias.append({
                        'id': i + 1,
                        'nombre': nombre,
                        'ruta': ruta,
                        'tipo': 'factura',
                        'url': f'/api/compras/evidencia/ver?ruta={ruta}'
                    })
        
        return jsonify({
            'factura_id': id,
            'numero': factura.numero_factura,
            'evidencias': evidencias,
            'total': len(evidencias)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@compras_old_bp.route('/evidencia/ver', methods=['GET'])
@jwt_required()
def ver_evidencia():
    """Ver/descargar archivo de evidencia"""
    try:
        ruta = request.args.get('ruta')
        if not ruta:
            return jsonify({'error': 'Ruta no especificada'}), 400
        
        if not os.path.exists(ruta):
            return jsonify({'error': 'Archivo no encontrado'}), 404
        
        return send_file(ruta, as_attachment=False)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@compras_old_bp.route('/ordenes/<int:id>/evidencias/<int:evidencia_id>', methods=['DELETE'])
@jwt_required()
def eliminar_evidencia_orden(id, evidencia_id):
    """Eliminar una evidencia específica de una Orden de Compra"""
    try:
        orden = OrdenCompra.query.get(id)
        if not orden:
            return jsonify({'error': 'Orden no encontrada'}), 404
        
        if not orden.evidencia_orden_ruta:
            return jsonify({'error': 'No hay evidencias para esta orden'}), 404
        
        rutas = orden.evidencia_orden_ruta.split('|')
        if evidencia_id < 1 or evidencia_id > len(rutas):
            return jsonify({'error': 'Evidencia no encontrada'}), 404
        
        # Eliminar archivo físico
        ruta_eliminar = rutas[evidencia_id - 1]
        if os.path.exists(ruta_eliminar):
            os.remove(ruta_eliminar)
        
        # Actualizar base de datos
        rutas.pop(evidencia_id - 1)
        orden.evidencia_orden_ruta = '|'.join(rutas) if rutas else None
        
        db.session.commit()
        return jsonify({'mensaje': 'Evidencia eliminada correctamente'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@compras_old_bp.route('/facturas/<int:id>/evidencias/<int:evidencia_id>', methods=['DELETE'])
@jwt_required()
def eliminar_evidencia_factura(id, evidencia_id):
    """Eliminar una evidencia específica de una Factura"""
    try:
        factura = Factura.query.get(id)
        if not factura:
            return jsonify({'error': 'Factura no encontrada'}), 404
        
        if not factura.evidencia_factura_ruta:
            return jsonify({'error': 'No hay evidencias para esta factura'}), 404
        
        rutas = factura.evidencia_factura_ruta.split('|')
        if evidencia_id < 1 or evidencia_id > len(rutas):
            return jsonify({'error': 'Evidencia no encontrada'}), 404
        
        # Eliminar archivo físico
        ruta_eliminar = rutas[evidencia_id - 1]
        if os.path.exists(ruta_eliminar):
            os.remove(ruta_eliminar)
        
        # Actualizar base de datos
        rutas.pop(evidencia_id - 1)
        factura.evidencia_factura_ruta = '|'.join(rutas) if rutas else None
        
        db.session.commit()
        return jsonify({'mensaje': 'Evidencia eliminada correctamente'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
