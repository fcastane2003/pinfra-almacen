"""
Rutas para reportes de auditoría de requisiciones

Endpoints para generar y descargar reportes de auditoría
con filtros por rango de número de requisición
"""

from flask import Blueprint, request, jsonify, current_app, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.services.servicio_reporte_auditoria import ServicioReporteAuditoria
import os

reportes_auditoria_bp = Blueprint(
    "reportes_auditoria", __name__, url_prefix="/api/reportes-auditoria"
)


@reportes_auditoria_bp.route("/generar", methods=["POST"])
@jwt_required()
def generar_reporte_auditoria():
    """
    Genera reporte de auditoría de requisiciones en Excel

    POST /api/reportes-auditoria/generar
    {
        "numero_inicio": 1,      (opcional)
        "numero_fin": 50,        (opcional)
        "completo": true         (opcional - ignora los rangos)
    }

    Si no se especifican parámetros, genera reporte completo
    """
    try:
        datos = request.get_json() or {}

        numero_inicio = datos.get("numero_inicio")
        numero_fin = datos.get("numero_fin")
        completo = datos.get("completo", False)

        # Convertir a enteros si se proporcionan
        if numero_inicio:
            try:
                numero_inicio = int(numero_inicio)
            except (ValueError, TypeError):
                return (
                    jsonify(
                        {"status": "error", "error": "numero_inicio debe ser un entero"}
                    ),
                    400,
                )

        if numero_fin:
            try:
                numero_fin = int(numero_fin)
            except (ValueError, TypeError):
                return (
                    jsonify(
                        {"status": "error", "error": "numero_fin debe ser un entero"}
                    ),
                    400,
                )

        usuario_id = get_jwt_identity()
        current_app.logger.info(f"Usuario {usuario_id} generando reporte de auditoría")

        # Si completo=true, ignorar rangos
        if completo:
            numero_inicio = None
            numero_fin = None

        resultado = ServicioReporteAuditoria.generar_reporte_auditoria(
            numero_inicio=numero_inicio,
            numero_fin=numero_fin,
            completar=completo,
        )

        if resultado.get("status") == "error":
            return jsonify(resultado), 400

        if resultado.get("status") == "no_data":
            return jsonify(resultado), 404

        return jsonify(resultado), 200

    except Exception as e:
        current_app.logger.error(f"Error generando reporte: {str(e)}")
        return jsonify({"status": "error", "error": str(e)}), 500


@reportes_auditoria_bp.route("/listar", methods=["GET"])
def listar_reportes_auditoria():
    """
    Lista todos los reportes de auditoría generados

    GET /api/reportes-auditoria/listar

    Retorna lista con nombre, tamaño y fecha de creación
    """
    try:
        # Obtener usuario si está autenticado (opcional)
        try:
            from flask_jwt_extended import get_jwt_identity

            usuario_id = get_jwt_identity()
            current_app.logger.info(
                f"Usuario {usuario_id} listando reportes de auditoría"
            )
        except:
            current_app.logger.info("Usuario anónimo listando reportes de auditoría")

        resultado = ServicioReporteAuditoria.obtener_lista_reportes()

        return jsonify(resultado), 200

    except Exception as e:
        current_app.logger.error(f"Error listando reportes: {str(e)}")
        return jsonify({"status": "error", "error": str(e)}), 500


@reportes_auditoria_bp.route("/descargar/<nombre_archivo>", methods=["GET"])
@jwt_required()
def descargar_reporte_auditoria(nombre_archivo):
    """
    Descarga un reporte de auditoría generado

    GET /api/reportes-auditoria/descargar/REPORTE_AUDITORIA_REQUISICIONES_COMPLETO_20260121_183922.xlsx

    Retorna el archivo Excel para descargar
    """
    try:
        usuario_id = get_jwt_identity()

        # Validar que el nombre no contenga caracteres peligrosos
        if ".." in nombre_archivo or "/" in nombre_archivo or "\\" in nombre_archivo:
            return (
                jsonify({"status": "error", "error": "Nombre de archivo inválido"}),
                400,
            )

        ruta_archivo = os.path.join(
            ServicioReporteAuditoria.RUTA_REPORTES, nombre_archivo
        )

        # Verificar que el archivo existe
        if not os.path.exists(ruta_archivo):
            current_app.logger.warning(
                f"Usuario {usuario_id} intentó descargar archivo inexistente: {nombre_archivo}"
            )
            return jsonify({"status": "error", "error": "Archivo no encontrado"}), 404

        current_app.logger.info(
            f"Usuario {usuario_id} descargando reporte: {nombre_archivo}"
        )

        return send_file(
            ruta_archivo,
            as_attachment=True,
            download_name=nombre_archivo,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

    except Exception as e:
        current_app.logger.error(f"Error descargando reporte: {str(e)}")
        return jsonify({"status": "error", "error": str(e)}), 500
