"""
API Routes para Proceso de Compra.
Fase 4: endpoints del flujo completo por rol.
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.models.proceso_compra import SolicitudCompra
from src.services.proceso_compra_service import ProcesoCompraService
from src.services.dashboard_service import DashboardService
from src.utils.auth_decorators import require_role
from src.utils.notificaciones import SistemaNotificaciones

proceso_compra_bp = Blueprint('proceso_compra', __name__)


@proceso_compra_bp.route('/solicitudes', methods=['GET'])
@jwt_required()
def listar_solicitudes():
    try:
        estado = request.args.get('estado')
        requisicion_id = request.args.get('requisicion_id', type=int)

        query = SolicitudCompra.query
        if estado:
            query = query.filter_by(estado=estado)
        if requisicion_id:
            query = query.filter_by(requisicion_id=requisicion_id)

        solicitudes = query.order_by(SolicitudCompra.id.desc()).all()
        return jsonify({'data': [s.to_dict() for s in solicitudes]}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@proceso_compra_bp.route('/solicitudes/<int:solicitud_id>', methods=['GET'])
@jwt_required()
def obtener_solicitud(solicitud_id):
    try:
        solicitud = SolicitudCompra.query.get(solicitud_id)
        if not solicitud:
            return jsonify({'error': 'Solicitud de compra no encontrada'}), 404
        return jsonify(solicitud.to_dict()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@proceso_compra_bp.route('/solicitudes', methods=['POST'])
@require_role('Administrador', 'Servicios Generales', 'Coordinador')
def crear_solicitud():
    try:
        data = request.get_json() or {}
        requisicion_id = data.get('requisicion_id')
        if not requisicion_id:
            return jsonify({'error': 'requisicion_id es requerido'}), 400

        usuario_id = int(get_jwt_identity())
        solicitud = ProcesoCompraService.iniciar_proceso_compra(
            requisicion_id=requisicion_id,
            usuario_id=usuario_id,
            observaciones=data.get('observaciones')
        )
        return jsonify(solicitud.to_dict()), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@proceso_compra_bp.route('/solicitudes/<int:solicitud_id>/enviar', methods=['POST'])
@require_role('Administrador', 'Servicios Generales')
def enviar_solicitud(solicitud_id):
    try:
        usuario_id = int(get_jwt_identity())
        solicitud_actual = SolicitudCompra.query.get(solicitud_id)
        estado_anterior = solicitud_actual.estado if solicitud_actual else None
        solicitud = ProcesoCompraService.cambiar_estado(
            solicitud_id=solicitud_id,
            estado_nuevo='ENVIADA',
            usuario_id=usuario_id
        )
        SistemaNotificaciones.notificar_cambio_estado(solicitud.id, estado_anterior, solicitud.estado)
        return jsonify(solicitud.to_dict()), 200
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@proceso_compra_bp.route('/solicitudes/<int:solicitud_id>/cotizar', methods=['POST'])
@require_role('Administrador', 'Jefe de Compras')
def iniciar_cotizacion(solicitud_id):
    try:
        usuario_id = int(get_jwt_identity())
        solicitud_actual = SolicitudCompra.query.get(solicitud_id)
        estado_anterior = solicitud_actual.estado if solicitud_actual else None
        solicitud = ProcesoCompraService.cambiar_estado(
            solicitud_id=solicitud_id,
            estado_nuevo='COTIZANDO',
            usuario_id=usuario_id
        )
        SistemaNotificaciones.notificar_cambio_estado(solicitud.id, estado_anterior, solicitud.estado)
        return jsonify(solicitud.to_dict()), 200
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@proceso_compra_bp.route('/solicitudes/<int:solicitud_id>/cotizaciones-recibidas', methods=['POST'])
@require_role('Administrador', 'Jefe de Compras')
def marcar_cotizaciones_recibidas(solicitud_id):
    try:
        usuario_id = int(get_jwt_identity())
        solicitud_actual = SolicitudCompra.query.get(solicitud_id)
        estado_anterior = solicitud_actual.estado if solicitud_actual else None
        solicitud = ProcesoCompraService.cambiar_estado(
            solicitud_id=solicitud_id,
            estado_nuevo='COTIZACIONES_RECIBIDAS',
            usuario_id=usuario_id
        )
        SistemaNotificaciones.notificar_cambio_estado(solicitud.id, estado_anterior, solicitud.estado)
        return jsonify(solicitud.to_dict()), 200
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@proceso_compra_bp.route('/solicitudes/<int:solicitud_id>/seleccionar-cotizacion', methods=['POST'])
@require_role('Administrador', 'Servicios Generales')
def seleccionar_cotizacion(solicitud_id):
    try:
        usuario_id = int(get_jwt_identity())
        solicitud_actual = SolicitudCompra.query.get(solicitud_id)
        estado_anterior = solicitud_actual.estado if solicitud_actual else None
        solicitud = ProcesoCompraService.cambiar_estado(
            solicitud_id=solicitud_id,
            estado_nuevo='COTIZACION_SELECCIONADA',
            usuario_id=usuario_id
        )
        solicitud = ProcesoCompraService.cambiar_estado(
            solicitud_id=solicitud.id,
            estado_nuevo='EN_REVISION_CXP',
            usuario_id=usuario_id
        )
        SistemaNotificaciones.notificar_cambio_estado(solicitud.id, estado_anterior, solicitud.estado)
        return jsonify(solicitud.to_dict()), 200
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@proceso_compra_bp.route('/solicitudes/<int:solicitud_id>/aprobar-cxp', methods=['POST'])
@require_role('Administrador', 'Cuentas por Pagar')
def aprobar_cxp(solicitud_id):
    try:
        usuario_id = int(get_jwt_identity())
        solicitud_actual = SolicitudCompra.query.get(solicitud_id)
        estado_anterior = solicitud_actual.estado if solicitud_actual else None
        solicitud = ProcesoCompraService.cambiar_estado(
            solicitud_id=solicitud_id,
            estado_nuevo='AUTORIZADA',
            usuario_id=usuario_id
        )
        SistemaNotificaciones.notificar_cambio_estado(solicitud.id, estado_anterior, solicitud.estado)
        SistemaNotificaciones.notificar_compra_aprobada(solicitud.id)
        return jsonify(solicitud.to_dict()), 200
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@proceso_compra_bp.route('/solicitudes/<int:solicitud_id>/rechazar-cxp', methods=['POST'])
@require_role('Administrador', 'Cuentas por Pagar')
def rechazar_cxp(solicitud_id):
    try:
        usuario_id = int(get_jwt_identity())
        solicitud_actual = SolicitudCompra.query.get(solicitud_id)
        estado_anterior = solicitud_actual.estado if solicitud_actual else None
        solicitud = ProcesoCompraService.cambiar_estado(
            solicitud_id=solicitud_id,
            estado_nuevo='RECHAZADA',
            usuario_id=usuario_id,
            observaciones=(request.get_json() or {}).get('observaciones')
        )
        SistemaNotificaciones.notificar_cambio_estado(solicitud.id, estado_anterior, solicitud.estado)
        return jsonify(solicitud.to_dict()), 200
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@proceso_compra_bp.route('/solicitudes/<int:solicitud_id>/generar-oc', methods=['POST'])
@require_role('Administrador', 'Jefe de Compras')
def generar_orden_compra(solicitud_id):
    try:
        data = request.get_json() or {}
        proveedor_id = data.get('proveedor_id')
        numero = data.get('numero')
        if not proveedor_id or not numero:
            return jsonify({'error': 'proveedor_id y numero son requeridos'}), 400

        usuario_id = int(get_jwt_identity())
        orden = ProcesoCompraService.generar_orden_compra(
            solicitud_id=solicitud_id,
            proveedor_id=proveedor_id,
            numero_orden=numero,
            usuario_id=usuario_id,
            observaciones=data.get('observaciones')
        )
        return jsonify({
            'id': orden.id,
            'numero': orden.numero,
            'requisicion_id': orden.requisicion_id,
            'total': float(orden.total or 0),
            'estado': orden.estado
        }), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@proceso_compra_bp.route('/solicitudes/<int:solicitud_id>/factura-recibida', methods=['POST'])
@require_role('Administrador', 'Cuentas por Pagar')
def marcar_factura_recibida(solicitud_id):
    try:
        usuario_id = int(get_jwt_identity())
        solicitud_actual = SolicitudCompra.query.get(solicitud_id)
        estado_anterior = solicitud_actual.estado if solicitud_actual else None
        solicitud = ProcesoCompraService.cambiar_estado(
            solicitud_id=solicitud_id,
            estado_nuevo='FACTURA_RECIBIDA',
            usuario_id=usuario_id
        )
        SistemaNotificaciones.notificar_cambio_estado(solicitud.id, estado_anterior, solicitud.estado)
        return jsonify(solicitud.to_dict()), 200
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@proceso_compra_bp.route('/solicitudes/<int:solicitud_id>/registrar-pago', methods=['POST'])
@require_role('Administrador', 'Cuentas por Pagar')
def registrar_pago(solicitud_id):
    try:
        data = request.get_json() or {}
        usuario_id = int(get_jwt_identity())
        pago = ProcesoCompraService.registrar_pago(
            solicitud_id=solicitud_id,
            pago_data=data,
            usuario_id=usuario_id
        )
        SistemaNotificaciones.notificar_pago_registrado(solicitud_id)
        return jsonify(pago.to_dict()), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@proceso_compra_bp.route('/dashboard/resumen', methods=['GET'])
@require_role('Administrador', 'Servicios Generales', 'Jefe de Compras', 'Cuentas por Pagar')
def dashboard_resumen():
    try:
        return jsonify(DashboardService.get_resumen_proceso_compra()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@proceso_compra_bp.route('/dashboard/kpis', methods=['GET'])
@require_role('Administrador', 'Servicios Generales', 'Jefe de Compras', 'Cuentas por Pagar')
def dashboard_kpis():
    try:
        return jsonify(DashboardService.get_metricas_clave()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@proceso_compra_bp.route('/dashboard/linea-tiempo/<int:requisicion_id>', methods=['GET'])
@require_role('Administrador', 'Servicios Generales', 'Jefe de Compras', 'Cuentas por Pagar')
def dashboard_linea_tiempo(requisicion_id):
    try:
        return jsonify({'data': DashboardService.get_linea_tiempo(requisicion_id)}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
