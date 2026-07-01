"""
API Routes para Módulo de Requisiciones
"""
from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from io import BytesIO
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from src.models import db
from src.models.requisiciones import Requisicion, RequisicionDetalle, RequisicionEstado
from src.models.inventario import Producto
from src.models.usuarios import Usuario
from src.services.proceso_compra_service import ProcesoCompraService
from src.utils.auth_decorators import require_role, require_permission, require_auth, jwt_required_flexible
from sqlalchemy import func
import os

requisiciones_bp = Blueprint('requisiciones', __name__, url_prefix='/api/requisiciones')


@requisiciones_bp.route('/requisiciones', methods=['GET'])
@jwt_required()
def get_requisiciones():
    """Obtener lista de requisiciones"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 100, type=int)  # Mostrar hasta 100 por página
        incluir_detalles = request.args.get('detalles', 'false').lower() == 'true'

        query = Requisicion.query  # Sin filtro de estado ni usuario
        pagination = query.order_by(Requisicion.fecha_solicitud.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )

        items = []
        for r in pagination.items:
            try:
                usuario_nombre = r.solicitante.nombre if r.solicitante else 'N/A'
            except:
                usuario_nombre = 'N/A'
            
            # Calcular total de requisición
            total_req = 0
            detalles_req = []
            for d in r.detalles:
                cantidad = float(d.cantidad_solicitada or 0)
                # Usar costo unitario del producto como proxy de precio
                precio = float(d.producto.costo_unitario or 0) if d.producto else 0
                total_req += cantidad * precio
                
                if incluir_detalles:
                    detalles_req.append({
                        'id': d.id,
                        'producto_id': d.producto_id,
                        'cantidad_solicitada': cantidad,
                        'precio_unitario': precio
                    })
            
            item = {
                'id': r.id,
                'folio': r.numero,
                'estado': r.estado,
                'fecha': r.fecha_solicitud.strftime('%d/%m/%Y') if r.fecha_solicitud else '',
                'usuario': usuario_nombre,
                'usuario_id': r.solicitante_id,
                'total': total_req
            }
            
            if incluir_detalles:
                item['detalles'] = detalles_req
            
            items.append(item)
        
        return jsonify({
            'data': items,
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page
        }), 200
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@requisiciones_bp.route('/requisiciones/<int:id>', methods=['GET'])
@jwt_required()
def get_requisicion(id):
    """Obtener detalle de una requisición"""
    try:
        req = Requisicion.query.get(id)
        if not req:
            return jsonify({'error': 'Requisición no encontrada'}), 404
        
        detalles = []
        for d in req.detalles:
            producto = d.producto
            detalles.append({
                'id': d.id,
                'producto_id': d.producto_id,
                'producto': producto.nombre if producto else None,
                'producto_sku': producto.sku if producto else '',
                'producto_descripcion': producto.descripcion if producto else '',
                'stock_disponible': float(producto.stock_actual) if producto else 0,
                'unidad_medida': producto.unidad_medida.codigo if producto and producto.unidad_medida else 'Un',
                'descripcion': producto.descripcion if producto else None,
                'cantidad_solicitada': float(d.cantidad_solicitada),
                'cantidad_entregada': float(d.cantidad_entregada) if d.cantidad_entregada else 0
            })
        
        return jsonify({
            'id': req.id,
            'numero': req.numero,
            'folio': req.numero,
            'estado': req.estado,
            'destino': req.destino or '',
            'turno_id': req.turno_id,
            'observaciones': req.observaciones or '',
            'fecha': req.fecha_solicitud.strftime('%Y-%m-%d') if req.fecha_solicitud else '',
            'usuario_id': req.solicitante_id,
            'usuario': req.solicitante.nombre if req.solicitante else None,
            'detalles': detalles
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@requisiciones_bp.route('/requisiciones', methods=['POST'])
@require_role('Administrador', 'Coordinador', 'Almacén', 'Supervisor de Intendencia', 'Auxiliar de Intendencia', 'Mantenimiento', 'Compras')
def create_requisicion():
    """Crear nueva requisición"""
    try:
        usuario_id = int(get_jwt_identity())
        data = request.get_json()
        
        # Validar que hay detalles
        if not data.get('detalles') or len(data.get('detalles', [])) == 0:
            return jsonify({'error': 'Debe incluir al menos un artículo en la requisición'}), 400
        
        # Generar número de requisición en formato REQ/DDMMYY-NNN
        from datetime import datetime
        ahora = datetime.now()
        year = ahora.strftime('%y')
        mes = ahora.strftime('%m')
        dia = ahora.strftime('%d')
        numero_secuencial = str(len(Requisicion.query.all()) + 1).zfill(3)
        numero = f"REQ/{dia}{mes}{year}-{numero_secuencial}"
        
        # Calcular semana del año (ISO 8601)
        semana = ahora.isocalendar()[1]
        
        req = Requisicion(
            numero=numero,
            estado='Pendiente',
            solicitante_id=usuario_id,
            fecha_solicitud=datetime.now(),
            semana=semana,
            destino=data.get('destino', ''),
            area_id=data.get('area_id'),
            turno_id=data.get('turno_id'),
            observaciones=data.get('observaciones', '')
        )
        
        db.session.add(req)
        db.session.flush()
        
        # Agregar detalles
        for detalle in data.get('detalles', []):
            rd = RequisicionDetalle(
                requisicion_id=req.id,
                producto_id=detalle.get('producto_id'),
                cantidad_solicitada=detalle.get('cantidad_solicitada', 1)
            )
            db.session.add(rd)
        
        db.session.commit()
        return jsonify({'id': req.id, 'folio': req.numero}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@requisiciones_bp.route('/requisiciones/<int:id>', methods=['PUT'])
@require_role('Administrador', 'Coordinador', 'Almacén', 'Supervisor de Intendencia', 'Auxiliar de Intendencia', 'Mantenimiento', 'Compras')
def update_requisicion(id):
    """Actualizar requisición"""
    try:
        req = Requisicion.query.get(id)
        if not req:
            return jsonify({'error': 'Requisición no encontrada'}), 404
        
        data = request.get_json()
        
        # Actualizar campos básicos
        if 'estado' in data:
            req.estado = data['estado']
        if 'destino' in data:
            req.destino = data['destino']
        if 'area_id' in data:
            req.area_id = data['area_id']
        if 'turno_id' in data:
            req.turno_id = data['turno_id']
        if 'observaciones' in data:
            req.observaciones = data['observaciones']
        
        # Si viene con detalles, actualizar detalles
        if 'detalles' in data:
            # Eliminar detalles anteriores
            RequisicionDetalle.query.filter_by(requisicion_id=id).delete()
            
            # Agregar nuevos detalles
            for detalle in data.get('detalles', []):
                rd = RequisicionDetalle(
                    requisicion_id=id,
                    producto_id=detalle.get('producto_id'),
                    cantidad_solicitada=detalle.get('cantidad_solicitada', 1)
                )
                db.session.add(rd)
        
        db.session.commit()
        return jsonify({'mensaje': 'Actualizado'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@requisiciones_bp.route('/requisiciones/<int:id>', methods=['DELETE'])
@require_role('Administrador', 'Coordinador', 'Almacén', 'Supervisor de Intendencia')
def delete_requisicion(id):
    """Eliminar requisición y restaurar stock si fue aprobada"""
    try:
        from src.models.inventario import MovimientoInventario
        
        req = Requisicion.query.get(id)
        if not req:
            return jsonify({'error': 'Requisición no encontrada'}), 404
        
        # Si fue aprobada, restaurar stock antes de eliminar
        if req.estado == 'Aprobada':
            for detalle in req.detalles:
                if detalle.producto:
                    producto = detalle.producto
                    cantidad = float(detalle.cantidad_solicitada or 0)
                    
                    # Restaurar stock
                    producto.stock_actual = (
                        float(producto.stock_actual or 0) + cantidad
                    )
                    
                    # Registrar movimiento de entrada (reversión)
                    movimiento = MovimientoInventario(
                        tipo='ENTRADA',
                        producto_id=detalle.producto_id,
                        cantidad=cantidad,
                        referencia_tipo='requisicion',
                        referencia_id=req.id,
                        usuario_id=req.solicitante_id,
                        observaciones=(
                            f"Reversión REQ {req.numero} (eliminada)"
                        )
                    )
                    db.session.add(movimiento)
        
        # Eliminar detalles asociados
        RequisicionDetalle.query.filter_by(requisicion_id=id).delete()
        
        db.session.delete(req)
        db.session.commit()
        return jsonify({'mensaje': 'Eliminado'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@requisiciones_bp.route('/requisiciones/<int:id>/aprobar', methods=['POST'])
@require_role('Administrador', 'Coordinador', 'Almacén', 'Supervisor de Intendencia')
def aprobar_requisicion(id):
    """Aprobar requisición y descontar stock automáticamente"""
    try:
        from src.models.inventario import MovimientoInventario
        usuario_id = int(get_jwt_identity())
        
        req = Requisicion.query.get(id)
        if not req:
            return jsonify({'error': 'Requisición no encontrada'}), 404
        
        req.estado = 'Aprobada'
        
        # Descontar stock de cada artículo en la requisición
        for detalle in req.detalles:
            if detalle.producto:
                producto = detalle.producto
                cantidad = float(detalle.cantidad_solicitada or 0)
                
                # Validar que hay stock suficiente
                stock_actual = float(producto.stock_actual or 0)
                if stock_actual < cantidad:
                    db.session.rollback()
                    return jsonify({'error': f'Stock insuficiente para {producto.nombre}. Disponible: {stock_actual}'}), 400
                
                # Restar del stock actual
                producto.stock_actual = stock_actual - cantidad
                
                # Registrar movimiento de salida
                movimiento = MovimientoInventario(
                    tipo='SALIDA',
                    producto_id=detalle.producto_id,
                    cantidad=cantidad,
                    referencia_tipo='requisicion',
                    referencia_id=req.id,
                    usuario_id=usuario_id,
                    observaciones=f"Salida por Requisición {req.numero} aprobada"
                )
                db.session.add(movimiento)

        # Iniciar flujo de proceso de compra de forma atómica con la aprobación
        ProcesoCompraService.iniciar_proceso_compra(
            requisicion_id=req.id,
            usuario_id=usuario_id,
            observaciones="Solicitud generada automáticamente al aprobar requisición",
            auto_commit=False
        )
        
        db.session.commit()
        return jsonify({'mensaje': 'Aprobada y stock descontado'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@requisiciones_bp.route('/requisiciones/<int:id>/rechazar', methods=['POST'])
@require_role('Administrador', 'Coordinador', 'Almacén', 'Supervisor de Intendencia')
def rechazar_requisicion(id):
    """Rechazar requisición y restaurar stock si fue aprobada"""
    try:
        from src.models.inventario import MovimientoInventario
        
        req = Requisicion.query.get(id)
        if not req:
            return jsonify({'error': 'Requisición no encontrada'}), 404
        
        # Si fue aprobada, restaurar stock
        if req.estado == 'Aprobada':
            for detalle in req.detalles:
                if detalle.producto:
                    producto = detalle.producto
                    cantidad = float(detalle.cantidad_solicitada or 0)
                    
                    # Restaurar stock
                    producto.stock_actual = (
                        float(producto.stock_actual or 0) + cantidad
                    )
                    
                    # Registrar movimiento de entrada (reversa)
                    movimiento = MovimientoInventario(
                        tipo='ENTRADA',
                        producto_id=detalle.producto_id,
                        cantidad=cantidad,
                        referencia_tipo='requisicion',
                        referencia_id=req.id,
                        usuario_id=req.solicitante_id,
                        observaciones=(
                            f"Reversión REQ {req.numero} (rechazada)"
                        )
                    )
                    db.session.add(movimiento)
        
        req.estado = 'Rechazada'
        db.session.commit()
        return jsonify({'mensaje': 'Rechazada y stock restaurado'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@requisiciones_bp.route('/estadisticas', methods=['GET'])
@jwt_required()
def get_estadisticas():
    """Obtener estadísticas de requisiciones"""
    try:
        total = Requisicion.query.count()
        pendientes = Requisicion.query.filter(Requisicion.estado.in_(['Pendiente', 'Borrador'])).count()
        aprobadas = Requisicion.query.filter(Requisicion.estado.in_(['Aprobada', 'Validada'])).count()
        rechazadas = Requisicion.query.filter_by(estado='Rechazada').count()
        
        return jsonify({
            'total': total,
            'pendientes': pendientes,
            'aprobadas': aprobadas,
            'rechazadas': rechazadas
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@requisiciones_bp.route('/requisiciones/<int:id>/exportar-pdf', methods=['GET'])
@jwt_required_flexible()
def exportar_pdf_requisicion(id):
    """Exportar requisición a PDF con diseño premium corporativo"""
    try:
        req = Requisicion.query.get(id)
        if not req:
            return jsonify({'error': 'Requisición no encontrada'}), 404
        
        from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
        from reportlab.pdfgen.canvas import Canvas
        from reportlab.lib.utils import ImageReader
        from reportlab.lib import colors as rl_colors
        import os
        
        pdf_buffer = BytesIO()
        pagesize = letter
        width, height = pagesize
        
        c = Canvas(pdf_buffer, pagesize=pagesize)
        
        # Colores corporativos premium
        DARK_BLUE = colors.HexColor('#1a3a52')
        ACCENT_BLUE = colors.HexColor('#2980b9')
        LIGHT_BLUE = colors.HexColor('#ecf0f1')
        GOLD = colors.HexColor('#d4a574')
        TEXT_DARK = colors.HexColor('#2c3e50')
        
        margin = 0.5 * inch
        
        # ===== ENCABEZADO PREMIUM =====
        # Fondo degradado simulado con rectángulos
        c.setFillColor(DARK_BLUE)
        c.rect(0, height - 1.2*inch, width, 1.2*inch, fill=1, stroke=0)
        
        # Línea decorativa dorada
        c.setStrokeColor(GOLD)
        c.setLineWidth(3)
        c.line(margin, height - 1.25*inch, width - margin, height - 1.25*inch)
        
        # Logo
        try:
            logo_path = 'static/images/logo.png'
            if os.path.exists(logo_path):
                img = ImageReader(logo_path)
                c.drawImage(img, margin + 0.2*inch, height - 1.05*inch, 
                           width=0.7*inch, height=0.7*inch)
        except:
            pass
        
        # Título principal
        c.setFont("Helvetica-Bold", 24)
        c.setFillColor(colors.white)
        c.drawString(margin + 1.0*inch, height - 0.65*inch, "SOLICITUD DE REQUISICIÓN")
        
        # Folio en esquina superior derecha
        c.setFont("Helvetica-Bold", 14)
        c.setFillColor(LIGHT_BLUE)
        c.drawRightString(width - margin, height - 0.55*inch, req.numero)
        # Subrayar el folio
        folio_text_width = c.stringWidth(req.numero, "Helvetica-Bold", 14)
        c.line(width - margin - folio_text_width, height - 0.60*inch, width - margin, height - 0.60*inch)
        
        # ===== SECCIÓN 1: INFORMACIÓN DEL SOLICITANTE =====
        y_pos = height - 1.5*inch
        
        # Etiqueta de sección con fondo
        c.setFillColor(ACCENT_BLUE)
        section_width = width - 2*margin
        c.rect(margin, y_pos - 0.25*inch, section_width, 0.25*inch, fill=1, stroke=0)
        
        c.setFont("Helvetica-Bold", 11)
        c.setFillColor(colors.white)
        c.drawCentredString(width/2, y_pos - 0.18*inch, "INFORMACIÓN DEL SOLICITANTE")
        
        # Línea decorativa
        c.setStrokeColor(GOLD)
        c.setLineWidth(1.5)
        c.line(margin, y_pos - 0.3*inch, width - margin, y_pos - 0.3*inch)
        
        y_pos -= 0.5*inch
        c.setFont("Helvetica", 9.5)
        c.setFillColor(TEXT_DARK)
        
        # Turno mapping
        turno_nombre = req.turno.nombre if req.turno else '-'
        if turno_nombre == 'Mañana':
            turno_nombre = 'Matutino'
        elif turno_nombre == 'Tarde':
            turno_nombre = 'Vespertino'
        elif turno_nombre == 'Noche':
            turno_nombre = 'Nocturno'
        
        semana = req.semana if req.semana else '-'
        destino = req.destino if req.destino else '-'
        solicitante = req.solicitante.nombre if req.solicitante else '-'
        fecha = req.fecha_solicitud.strftime('%d/%m/%Y') if req.fecha_solicitud else '-'
        
        # Datos en dos columnas
        col1_x = margin + 0.15*inch
        col2_x = width / 2
        
        # Fila 1
        c.drawString(col1_x, y_pos, "Solicitante:")
        c.setFont("Helvetica-Bold", 9.5)
        c.drawString(col1_x + 1.3*inch, y_pos, solicitante)
        
        c.setFont("Helvetica", 9.5)
        c.drawString(col2_x, y_pos, "Semana:")
        c.setFont("Helvetica-Bold", 9.5)
        c.drawString(col2_x + 0.8*inch, y_pos, str(semana))
        
        # Fila 2
        y_pos -= 0.25*inch
        c.setFont("Helvetica", 9.5)
        c.drawString(col1_x, y_pos, "Área:")
        c.setFont("Helvetica-Bold", 9.5)
        c.drawString(col1_x + 1.3*inch, y_pos, "SERVICIOS GENERALES")
        
        c.setFont("Helvetica", 9.5)
        c.drawString(col2_x, y_pos, "Fecha:")
        c.setFont("Helvetica-Bold", 9.5)
        c.drawString(col2_x + 0.8*inch, y_pos, fecha)
        
        # Fila 3
        y_pos -= 0.25*inch
        c.setFont("Helvetica", 9.5)
        c.drawString(col1_x, y_pos, "Turno:")
        c.setFont("Helvetica-Bold", 9.5)
        c.drawString(col1_x + 1.3*inch, y_pos, turno_nombre)
        
        c.setFont("Helvetica", 9.5)
        c.drawString(col2_x, y_pos, "Destino:")
        c.setFont("Helvetica-Bold", 9.5)
        c.drawString(col2_x + 0.8*inch, y_pos, destino)
        
        # ===== SECCIÓN 2: PRODUCTOS SOLICITADOS =====
        y_pos -= 0.5*inch
        
        # Etiqueta de sección
        c.setFillColor(ACCENT_BLUE)
        c.rect(margin, y_pos - 0.25*inch, section_width, 0.25*inch, fill=1, stroke=0)
        
        c.setFont("Helvetica-Bold", 11)
        c.setFillColor(colors.white)
        c.drawCentredString(width/2, y_pos - 0.18*inch, "PRODUCTOS SOLICITADOS")
        
        # Línea decorativa
        c.setStrokeColor(GOLD)
        c.setLineWidth(1.5)
        c.line(margin, y_pos - 0.3*inch, width - margin, y_pos - 0.3*inch)
        
        y_pos -= 0.4*inch
        
        # Encabezados de tabla
        c.setFillColor(DARK_BLUE)
        c.rect(margin + 0.15*inch, y_pos - 0.22*inch, 
               width - 2*(margin + 0.15*inch), 0.22*inch, fill=1, stroke=0)
        
        c.setFont("Helvetica-Bold", 9)
        c.setFillColor(colors.white)
        
        col_positions = [
            (margin + 0.25*inch, "Código"),
            (margin + 1.0*inch, "Producto"),
            (margin + 2.2*inch, "Descripción"),
            (margin + 4.3*inch, "Unidad"),
            (margin + 5.1*inch, "Cantidad")
        ]
        
        for x_pos, header_text in col_positions:
            c.drawString(x_pos, y_pos - 0.15*inch, header_text)
        
        # Datos de productos
        y_pos -= 0.3*inch
        c.setFont("Helvetica", 8.5)
        c.setFillColor(TEXT_DARK)
        
        row_height = 0.22*inch
        row_number = 1  # Iniciamos numeración desde el primer producto
        
        for idx, detalle in enumerate(req.detalles):
            # Fondo alternado con colores suaves
            if idx % 2 == 0:
                c.setFillColor(LIGHT_BLUE)
            else:
                c.setFillColor(colors.white)
            
            c.rect(margin + 0.15*inch, y_pos - row_height,
                   width - 2*(margin + 0.15*inch), row_height, fill=1, stroke=0)
            
            # Línea separadora sutil
            c.setStrokeColor(colors.HexColor('#d5dbdb'))
            c.setLineWidth(0.5)
            c.line(margin + 0.15*inch, y_pos - row_height,
                   width - margin - 0.15*inch, y_pos - row_height)
            
            c.setFillColor(TEXT_DARK)
            
            # Número de fila
            c.setFont("Helvetica", 7)
            c.setFillColor(colors.HexColor('#7f8c8d'))
            c.drawString(margin + 0.18*inch, y_pos - row_height + 0.08*inch, str(row_number))
            c.setFillColor(TEXT_DARK)
            
            # Código
            if detalle.producto:
                codigo = f"PROD-{str(detalle.producto.id).zfill(3)}"
            else:
                codigo = '-'
            c.setFont("Helvetica", 8.5)
            c.drawString(margin + 0.25*inch, y_pos - 0.16*inch, codigo)
            
            # Producto (truncado si es largo)
            producto = (detalle.producto.nombre if detalle.producto else '-')[:22]
            c.drawString(margin + 1.0*inch, y_pos - 0.16*inch, producto)
            
            # Descripción
            desc = (detalle.producto.descripcion if detalle.producto else '-' or '-')[:28]
            c.drawString(margin + 2.2*inch, y_pos - 0.16*inch, desc)
            
            # Unidad
            unidad = '-'
            if detalle.producto and detalle.producto.unidad_medida:
                unidad = detalle.producto.unidad_medida.nombre
            c.drawString(margin + 4.3*inch, y_pos - 0.16*inch, unidad)
            
            # Cantidad
            cantidad = f"{float(detalle.cantidad_solicitada):.0f}" if detalle.cantidad_solicitada else '0'
            c.drawRightString(margin + 5.4*inch, y_pos - 0.16*inch, cantidad)
            
            row_number += 1
            y_pos -= row_height
        
        # Agregar filas numeradas en blanco hasta completar 20 filas totales
        remaining_rows = max(0, 20 - len(req.detalles))
        for blank_row in range(remaining_rows):
            # Fondo alternado
            if blank_row % 2 == 0:
                c.setFillColor(LIGHT_BLUE)
            else:
                c.setFillColor(colors.white)
            
            c.rect(margin + 0.15*inch, y_pos - row_height,
                   width - 2*(margin + 0.15*inch), row_height, fill=1, stroke=0)
            
            # Línea separadora sutil
            c.setStrokeColor(colors.HexColor('#d5dbdb'))
            c.setLineWidth(0.5)
            c.line(margin + 0.15*inch, y_pos - row_height,
                   width - margin - 0.15*inch, y_pos - row_height)
            
            # Número de fila
            c.setFillColor(colors.HexColor('#7f8c8d'))
            c.setFont("Helvetica", 7)
            c.drawString(margin + 0.18*inch, y_pos - row_height + 0.08*inch, str(row_number))
            
            row_number += 1
            y_pos -= row_height
        
        # Línea de cierre de tabla
        c.setStrokeColor(DARK_BLUE)
        c.setLineWidth(1.5)
        c.line(margin + 0.15*inch, y_pos, 
               width - margin - 0.15*inch, y_pos)
        
        # ===== SECCIÓN 3: OBSERVACIONES (SIEMPRE MOSTRAR CON 6 FILAS) =====
        y_pos -= 0.35*inch
        
        c.setFillColor(ACCENT_BLUE)
        obs_header_width = width - 2*margin
        c.rect(margin, y_pos - 0.25*inch, obs_header_width, 0.25*inch, fill=1, stroke=0)
        
        c.setFont("Helvetica-Bold", 11)
        c.setFillColor(colors.white)
        c.drawCentredString(margin + obs_header_width/2, y_pos - 0.18*inch, "OBSERVACIONES")
        
        c.setStrokeColor(GOLD)
        c.setLineWidth(1.5)
        c.line(margin, y_pos - 0.3*inch, width - margin, y_pos - 0.3*inch)
        
        y_pos -= 0.3*inch
        c.setFont("Helvetica", 8.5)
        c.setFillColor(TEXT_DARK)
        
        obs_row_height = 0.22*inch
        
        # Mostrar texto de observaciones si existe
        if req.observaciones:
            from textwrap import wrap
            obs_lines = wrap(req.observaciones, 90)
            obs_row_count = 0
            for line in obs_lines:
                if obs_row_count < 6:
                    # Fondo alternado
                    if obs_row_count % 2 == 0:
                        c.setFillColor(LIGHT_BLUE)
                    else:
                        c.setFillColor(colors.white)
                    
                    c.rect(margin + 0.15*inch, y_pos - obs_row_height,
                           width - 2*(margin + 0.15*inch), obs_row_height, fill=1, stroke=0)
                    
                    # Línea separadora
                    c.setStrokeColor(colors.HexColor('#d5dbdb'))
                    c.setLineWidth(0.5)
                    c.line(margin + 0.15*inch, y_pos - obs_row_height,
                           width - margin - 0.15*inch, y_pos - obs_row_height)
                    
                    c.setFillColor(TEXT_DARK)
                    c.drawString(margin + 0.25*inch, y_pos - 0.12*inch, line)
                    
                    obs_row_count += 1
                    y_pos -= obs_row_height
        else:
            obs_row_count = 0
        
        # Agregar filas vacías para completar 6 filas
        while obs_row_count < 6:
            if obs_row_count % 2 == 0:
                c.setFillColor(LIGHT_BLUE)
            else:
                c.setFillColor(colors.white)
            
            c.rect(margin + 0.15*inch, y_pos - obs_row_height,
                   width - 2*(margin + 0.15*inch), obs_row_height, fill=1, stroke=0)
            
            # Línea separadora
            c.setStrokeColor(colors.HexColor('#d5dbdb'))
            c.setLineWidth(0.5)
            c.line(margin + 0.15*inch, y_pos - obs_row_height,
                   width - margin - 0.15*inch, y_pos - obs_row_height)
            
            obs_row_count += 1
            y_pos -= obs_row_height
        
        # ===== FOOTER PREMIUM =====
        c.setStrokeColor(GOLD)
        c.setLineWidth(2)
        c.line(margin, 0.4*inch, width - margin, 0.4*inch)
        
        c.setFont("Helvetica", 8)
        c.setFillColor(colors.HexColor('#95a5a6'))
        footer_text = f"Sistema de Gestión de Requisiciones • Documento generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}"
        c.drawCentredString(width/2, 0.25*inch, footer_text)
        
        # Número de página
        c.setFont("Helvetica", 7)
        c.drawRightString(width - margin, 0.25*inch, "Pág. 1")
        
        c.showPage()
        c.save()
        pdf_buffer.seek(0)
        
        from flask import make_response
        response = make_response(send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f'Requisicion_{req.numero}.pdf'
        ))
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
        return response
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500



@requisiciones_bp.route('/requisiciones/<int:id>/exportar-excel', methods=['GET'])
@jwt_required_flexible()
def exportar_excel_requisicion(id):
    """Exportar requisición a Excel con diseño profesional corporativo"""
    try:
        from openpyxl.drawing.image import Image as XLImage
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
        from openpyxl.utils import get_column_letter
        
        req = Requisicion.query.get(id)
        if not req:
            return jsonify({'error': 'Requisición no encontrada'}), 404
        
        wb = Workbook()
        ws = wb.active
        ws.title = "Requisición"
        
        # ===== DEFINIR COLORES CORPORATIVOS =====
        DARK_BLUE = "1a3a52"
        ACCENT_BLUE = "2980b9"
        LIGHT_BLUE = "ecf0f1"
        GOLD = "d4a574"
        TEXT_DARK = "2c3e50"
        
        # ===== ESTILOS =====
        title_font = Font(bold=True, size=18, color="FFFFFF")
        section_header_font = Font(bold=True, size=12, color="FFFFFF")
        label_font = Font(bold=True, size=11, color=TEXT_DARK)
        normal_font = Font(size=10, color=TEXT_DARK)
        table_header_font = Font(bold=True, size=11, color="FFFFFF")
        
        header_fill = PatternFill(start_color=ACCENT_BLUE, end_color=ACCENT_BLUE, fill_type="solid")
        light_fill = PatternFill(start_color=LIGHT_BLUE, end_color=LIGHT_BLUE, fill_type="solid")
        dark_header_fill = PatternFill(start_color=DARK_BLUE, end_color=DARK_BLUE, fill_type="solid")
        
        thin_border = Border(
            left=Side(style='thin', color='d5dbdb'),
            right=Side(style='thin', color='d5dbdb'),
            top=Side(style='thin', color='d5dbdb'),
            bottom=Side(style='thin', color='d5dbdb')
        )
        
        # ===== ANCHO DE COLUMNAS =====
        ws.column_dimensions['A'].width = 5
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 20
        ws.column_dimensions['D'].width = 28
        ws.column_dimensions['E'].width = 16
        ws.column_dimensions['F'].width = 13
        
        fila = 1
        
        # ===== HEADER PREMIUM CON LOGO =====
        # Agregar logo con mejor proporción
        try:
            logo_path = 'static/images/logo.png'
            img = XLImage(logo_path)
            img.width = 50
            img.height = 50
            ws.add_image(img, 'A1')
        except:
            pass
        
        # Título en B1-D1
        ws.merge_cells('B1:D1')
        ws['B1'].fill = dark_header_fill
        ws['B1'].font = title_font
        ws['B1'].value = 'SOLICITUD DE REQUISICIÓN'
        ws['B1'].alignment = Alignment(horizontal='center', vertical='center')
        
        # Número de requisición subrayado en E1-F1
        ws.merge_cells('E1:F1')
        ws['E1'].fill = dark_header_fill
        ws['E1'].font = Font(bold=True, size=12, color="FFFFFF", underline="single")
        ws['E1'].value = req.numero
        ws['E1'].alignment = Alignment(horizontal='right', vertical='center')
        
        ws.row_dimensions[1].height = 40
        
        fila = 2
        
        # ===== SECCIÓN: INFORMACIÓN DEL SOLICITANTE =====
        ws.merge_cells(f'A{fila}:F{fila}')
        ws[f'A{fila}'].fill = header_fill
        ws[f'A{fila}'].font = section_header_font
        ws[f'A{fila}'].value = 'INFORMACIÓN DEL SOLICITANTE'
        ws[f'A{fila}'].alignment = Alignment(horizontal='center', vertical='center')
        ws.row_dimensions[fila].height = 22
        fila += 1
        
        # Datos del solicitante en 2 filas
        turno_nombre = req.turno.nombre if req.turno else '-'
        if turno_nombre == 'Mañana':
            turno_nombre = 'Matutino'
        elif turno_nombre == 'Tarde':
            turno_nombre = 'Vespertino'
        elif turno_nombre == 'Noche':
            turno_nombre = 'Nocturno'
        
        # Fila 1: Solicitante | Semana | Área
        ws[f'A{fila}'] = 'Solicitante:'
        ws[f'A{fila}'].font = label_font
        ws[f'B{fila}'] = req.solicitante.nombre if req.solicitante else '-'
        ws[f'B{fila}'].font = normal_font
        
        ws[f'C{fila}'] = 'Semana:'
        ws[f'C{fila}'].font = label_font
        ws[f'D{fila}'] = str(req.semana) if req.semana else '-'
        ws[f'D{fila}'].font = normal_font
        
        ws[f'E{fila}'] = 'Área:'
        ws[f'E{fila}'].font = label_font
        ws[f'F{fila}'] = 'SERVICIOS GENERALES'
        ws[f'F{fila}'].font = normal_font
        
        ws.row_dimensions[fila].height = 22
        fila += 1
        
        # Fila 2: Fecha | Turno | Destino
        ws[f'A{fila}'] = 'Fecha:'
        ws[f'A{fila}'].font = label_font
        ws[f'B{fila}'] = req.fecha_solicitud.strftime('%d/%m/%Y') if req.fecha_solicitud else '-'
        ws[f'B{fila}'].font = normal_font
        
        ws[f'C{fila}'] = 'Turno:'
        ws[f'C{fila}'].font = label_font
        ws[f'D{fila}'] = turno_nombre
        ws[f'D{fila}'].font = normal_font
        
        ws[f'E{fila}'] = 'Destino:'
        ws[f'E{fila}'].font = label_font
        ws[f'F{fila}'] = req.destino or '-'
        ws[f'F{fila}'].font = normal_font
        
        ws.row_dimensions[fila].height = 22
        fila += 1
        fila += 1  # Espacio
        
        # ===== SECCIÓN: PRODUCTOS SOLICITADOS =====
        ws.merge_cells(f'A{fila}:F{fila}')
        ws[f'A{fila}'].fill = header_fill
        ws[f'A{fila}'].font = section_header_font
        ws[f'A{fila}'].value = 'PRODUCTOS SOLICITADOS'
        ws[f'A{fila}'].alignment = Alignment(horizontal='center', vertical='center')
        ws.row_dimensions[fila].height = 22
        fila += 1
        
        # Encabezados de tabla
        headers = ['#', 'Código', 'Producto', 'Descripción', 'Unidad', 'Cantidad']
        for col_idx, header in enumerate(headers, 1):
            cell = ws.cell(row=fila, column=col_idx)
            cell.value = header
            cell.font = table_header_font
            cell.fill = dark_header_fill
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.border = thin_border
        
        ws.row_dimensions[fila].height = 20
        fila += 1
        
        # Datos de productos
        row_number = 1
        for detalle in req.detalles:
            if detalle.producto:
                codigo = f"PROD-{str(detalle.producto.id).zfill(3)}"
            else:
                codigo = '-'
            
            producto_nombre = (detalle.producto.nombre if detalle.producto else '-')[:25]
            descripcion = (detalle.producto.descripcion or '-')[:35]
            unidad = '-'
            if detalle.producto and detalle.producto.unidad_medida:
                unidad = detalle.producto.unidad_medida.nombre
            cantidad = f"{float(detalle.cantidad_solicitada):.0f}" if detalle.cantidad_solicitada else '0'
            
            # Color alternado
            bg_color = LIGHT_BLUE if row_number % 2 == 1 else "ffffff"
            fill = PatternFill(start_color=bg_color, end_color=bg_color, fill_type="solid")
            
            ws[f'A{fila}'] = row_number
            ws[f'A{fila}'].font = normal_font
            ws[f'A{fila}'].alignment = Alignment(horizontal='center')
            ws[f'A{fila}'].fill = fill
            ws[f'A{fila}'].border = thin_border
            
            ws[f'B{fila}'] = codigo
            ws[f'B{fila}'].font = normal_font
            ws[f'B{fila}'].alignment = Alignment(horizontal='center')
            ws[f'B{fila}'].fill = fill
            ws[f'B{fila}'].border = thin_border
            
            ws[f'C{fila}'] = producto_nombre
            ws[f'C{fila}'].font = normal_font
            ws[f'C{fila}'].fill = fill
            ws[f'C{fila}'].border = thin_border
            
            ws[f'D{fila}'] = descripcion
            ws[f'D{fila}'].font = normal_font
            ws[f'D{fila}'].fill = fill
            ws[f'D{fila}'].border = thin_border
            
            ws[f'E{fila}'] = unidad
            ws[f'E{fila}'].font = normal_font
            ws[f'E{fila}'].alignment = Alignment(horizontal='center')
            ws[f'E{fila}'].fill = fill
            ws[f'E{fila}'].border = thin_border
            
            ws[f'F{fila}'] = cantidad
            ws[f'F{fila}'].font = normal_font
            ws[f'F{fila}'].alignment = Alignment(horizontal='center')
            ws[f'F{fila}'].fill = fill
            ws[f'F{fila}'].border = thin_border
            
            ws.row_dimensions[fila].height = 22
            row_number += 1
            fila += 1
        
        # Filas en blanco hasta completar 20
        remaining_rows = max(0, 20 - len(req.detalles))
        for blank_idx in range(remaining_rows):
            bg_color = LIGHT_BLUE if row_number % 2 == 1 else "ffffff"
            fill = PatternFill(start_color=bg_color, end_color=bg_color, fill_type="solid")
            
            for col in range(1, 7):
                cell = ws.cell(row=fila, column=col)
                cell.fill = fill
                cell.border = thin_border
            
            ws.row_dimensions[fila].height = 22
            row_number += 1
            fila += 1
        
        fila += 1  # Espacio
        
        # ===== SECCIÓN: OBSERVACIONES (6 FILAS) =====
        ws.merge_cells(f'A{fila}:F{fila}')
        ws[f'A{fila}'].fill = header_fill
        ws[f'A{fila}'].font = section_header_font
        ws[f'A{fila}'].value = 'OBSERVACIONES'
        ws[f'A{fila}'].alignment = Alignment(horizontal='center', vertical='center')
        ws.row_dimensions[fila].height = 22
        fila += 1
        
        # 6 filas de observaciones
        obs_lines = []
        if req.observaciones:
            obs_lines = req.observaciones.split('\n')
        
        for obs_idx in range(6):
            bg_color = LIGHT_BLUE if obs_idx % 2 == 0 else "ffffff"
            fill = PatternFill(start_color=bg_color, end_color=bg_color, fill_type="solid")
            
            ws.merge_cells(f'A{fila}:F{fila}')
            if obs_idx < len(obs_lines):
                ws[f'A{fila}'].value = obs_lines[obs_idx]
            
            ws[f'A{fila}'].font = normal_font
            ws[f'A{fila}'].alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)
            ws[f'A{fila}'].fill = fill
            ws[f'A{fila}'].border = thin_border
            
            ws.row_dimensions[fila].height = 22
            fila += 1
        
        # ===== FOOTER =====
        fila += 1
        footer_text = f"Documento generado el {datetime.now().strftime('%d/%m/%Y a las %H:%M')}"
        ws[f'A{fila}'] = footer_text
        ws[f'A{fila}'].font = Font(size=8, italic=True, color="999999")
        
        # ===== DIMENSIONES FINALES OPTIMIZADAS CON AJUSTE AUTOMÁTICO =====
        # Ancho de columnas con ajuste automático para mejor presentación
        ws.column_dimensions['A'].width = 5      # # (número de fila)
        ws.column_dimensions['B'].width = 15     # Código (auto ajusta al contenido)
        ws.column_dimensions['C'].width = 22     # Producto (auto ajusta al contenido)
        ws.column_dimensions['D'].width = 36     # Descripción (auto ajusta al contenido)
        ws.column_dimensions['E'].width = 18     # Unidad (auto ajusta al contenido)
        ws.column_dimensions['F'].width = 14     # Cantidad (centrado, pequeño)
        
        # Altura del header
        ws.row_dimensions[1].height = 40
        
        # Altura de secciones y datos
        for row_num in range(2, fila + 1):
            ws.row_dimensions[row_num].height = 22  # Consistente con PDF
        
        # Guardar en buffer
        excel_buffer = BytesIO()
        wb.save(excel_buffer)
        excel_buffer.seek(0)
        
        from flask import make_response
        response = make_response(send_file(
            excel_buffer,
            mimetype=(
                'application/vnd.openxmlformats'
                '-officedocument.spreadsheetml.sheet'
            ),
            as_attachment=True,
            download_name=f'Requisicion_{req.numero}.xlsx'
        ))
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
        return response
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500
