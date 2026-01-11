"""
FASE 3 OPTION 2: Test Suite - Compliance Service
Pruebas exhaustivas del servicio de cumplimiento GDPR
"""

import pytest
from src.services.compliance_service import (
    ComplianceService,
    ComplianceLevel,
    DataRetentionPolicy,
)


class TestComplianceService:
    """Pruebas para ComplianceService"""

    @pytest.fixture
    def compliance(self):
        """Crea una nueva instancia para cada test"""
        return ComplianceService()

    def test_crear_compliance_service(self, compliance):
        """Verifica creación del servicio"""
        assert compliance is not None
        assert len(compliance.politicas_retencion) > 0
        assert len(compliance.campos_pii) > 0
        assert len(compliance.campos_sensibles) > 0

    def test_politicas_retencion_configuradas(self, compliance):
        """Verifica que políticas de retención estén configuradas"""
        assert "auditoria_logs" in compliance.politicas_retencion
        assert "personal_data" in compliance.politicas_retencion
        assert "session_logs" in compliance.politicas_retencion
        assert compliance.politicas_retencion["auditoria_logs"] == 365

    def test_campos_pii_definidos(self, compliance):
        """Verifica que campos PII están definidos"""
        campos_esperados = {"email", "telefono", "cedula", "firma_digital"}
        assert campos_esperados.issubset(compliance.campos_pii)

    def test_campos_sensibles_definidos(self, compliance):
        """Verifica que campos sensibles están definidos"""
        campos_esperados = {"password_hash", "token", "api_key"}
        assert campos_esperados.issubset(compliance.campos_sensibles)

    def test_evaluar_cumplimiento(self, compliance):
        """Verifica evaluación de cumplimiento GDPR"""
        evaluacion = compliance.evaluar_cumplimiento()

        assert "timestamp" in evaluacion
        assert "nivel_general" in evaluacion
        assert "areas" in evaluacion
        assert "score_porcentual" in evaluacion
        assert 0 <= evaluacion["score_porcentual"] <= 100

    def test_evaluar_cumplimiento_areas(self, compliance):
        """Verifica que evaluación incluye todas las áreas"""
        evaluacion = compliance.evaluar_cumplimiento()
        areas_esperadas = {
            "encriptacion",
            "retencion",
            "consentimientos",
            "acceso",
            "auditoria",
        }
        assert areas_esperadas.issubset(set(evaluacion["areas"].keys()))

    def test_evaluar_cumplimiento_score_alto(self, compliance):
        """Verifica que score de cumplimiento es alto (>80)"""
        evaluacion = compliance.evaluar_cumplimiento()
        assert evaluacion["score_porcentual"] > 80
        assert evaluacion["nivel_general"] == ComplianceLevel.COMPLIANT.value

    def test_registrar_consentimiento(self, compliance):
        """Verifica registro de consentimiento"""
        consentimiento = compliance.registrar_consentimiento(1, "marketing", True)

        assert consentimiento["usuario_id"] == 1
        assert consentimiento["tipo"] == "marketing"
        assert consentimiento["otorgado"] is True
        assert "timestamp" in consentimiento

    def test_registrar_multiples_consentimientos(self, compliance):
        """Verifica registro de múltiples consentimientos"""
        compliance.registrar_consentimiento(1, "marketing", True)
        compliance.registrar_consentimiento(1, "analytics", False)
        compliance.registrar_consentimiento(1, "data_processing", True)

        assert len(compliance.consentimientos[1]) == 3

    def test_exportar_datos_usuario(self, compliance):
        """Verifica exportación de datos de usuario"""
        exportacion = compliance.exportar_datos_usuario(1)

        assert "usuario_id" in exportacion
        assert "timestamp" in exportacion
        assert "datos" in exportacion
        assert "hash_integridad" in exportacion

    def test_exportar_datos_estructura(self, compliance):
        """Verifica estructura de datos exportados"""
        exportacion = compliance.exportar_datos_usuario(1)
        datos = exportacion["datos"]

        assert "perfil" in datos
        assert "consentimientos" in datos
        assert "actividad" in datos
        assert "datos_personales" in datos

    def test_eliminar_datos_usuario(self, compliance):
        """Verifica eliminación de datos de usuario"""
        resultado = compliance.eliminar_datos_usuario(1, "usuario_solicitud")

        assert resultado["usuario_id"] == 1
        assert "datos_eliminados" in resultado
        assert "datos_retenidos" in resultado
        assert "confirmacion" in resultado

    def test_eliminar_datos_retiene_auditoria(self, compliance):
        """Verifica que eliminación retiene logs de auditoría"""
        resultado = compliance.eliminar_datos_usuario(1)

        # Debe retener logs de auditoría
        assert resultado["datos_retenidos"]["logs_auditoria"] is not None

    def test_generar_reporte_gdpr(self, compliance):
        """Verifica generación de reporte GDPR"""
        reporte = compliance.generar_reporte_gdpr(30)

        assert "periodo" in reporte
        assert "evaluacion_cumplimiento" in reporte
        assert "metricas" in reporte
        assert "datos_procesados" in reporte
        assert "recomendaciones" in reporte

    def test_generar_reporte_gdpr_periodo(self, compliance):
        """Verifica que reporte respeta período especificado"""
        reporte = compliance.generar_reporte_gdpr(90)
        assert reporte["periodo"]["dias"] == 90

    def test_generar_reporte_auditoria_completo(self, compliance):
        """Verifica generación de reporte de auditoría completo"""
        reporte = compliance.generar_reporte_auditoria("completo")

        assert reporte["tipo"] == "completo"
        assert "eventos_registrados" in reporte
        assert "usuarios_activos" in reporte
        assert "endpoints_monitoreados" in reporte

    def test_generar_reporte_auditoria_detallado(self, compliance):
        """Verifica generación de reporte de auditoría detallado"""
        reporte = compliance.generar_reporte_auditoria("detallado")

        assert reporte["tipo"] == "detallado"
        assert "eventos_por_categoria" in reporte
        assert "alertas_seguridad" in reporte

    def test_validar_politica_retencion(self, compliance):
        """Verifica validación de política de retención"""
        resultado = compliance.validar_politica_retencion("auditoria_logs")

        assert resultado["tabla"] == "auditoria_logs"
        assert "dias_retencion" in resultado
        assert "fecha_corte" in resultado
        assert resultado["estado"] == "cumple"

    def test_obtener_estado_privacidad(self, compliance):
        """Verifica obtención de estado de privacidad"""
        estado = compliance.obtener_estado_privacidad()

        assert "timestamp" in estado
        assert "status" in estado
        assert "componentes" in estado
        assert "compliance_score" in estado

    def test_estado_privacidad_componentes(self, compliance):
        """Verifica estructura de componentes de privacidad"""
        estado = compliance.obtener_estado_privacidad()
        componentes = estado["componentes"]

        assert "encriptacion" in componentes
        assert "audit_logging" in componentes
        assert "data_retention" in componentes
        assert "consentimiento" in componentes

    def test_compliance_score_rango_valido(self, compliance):
        """Verifica que compliance score está en rango válido"""
        estado = compliance.obtener_estado_privacidad()
        score = estado["compliance_score"]
        assert 0 <= score <= 100

    def test_campos_pii_son_strings(self, compliance):
        """Verifica que campos PII son strings"""
        for campo in compliance.campos_pii:
            assert isinstance(campo, str)

    def test_politicas_son_enteros_positivos(self, compliance):
        """Verifica que políticas son enteros positivos o -1"""
        for tipo, dias in compliance.politicas_retencion.items():
            assert isinstance(dias, int)
            assert dias > 0 or dias == -1

    def test_consentimientos_vacios_al_inicio(self, compliance):
        """Verifica que consentimientos están vacíos al iniciar"""
        assert len(compliance.consentimientos) == 0

    def test_datos_exportados_vacíos_al_inicio(self, compliance):
        """Verifica que datos_exportados está vacío al iniciar"""
        assert len(compliance.datos_exportados) == 0

    def test_multiples_usuarios_exportacion(self, compliance):
        """Verifica exportación de múltiples usuarios"""
        compliance.exportar_datos_usuario(1)
        compliance.exportar_datos_usuario(2)
        compliance.exportar_datos_usuario(3)

        assert len(compliance.datos_exportados) == 3

    def test_hash_integridad_diferente_por_usuario(self, compliance):
        """Verifica que hash de integridad es diferente por usuario"""
        exp1 = compliance.exportar_datos_usuario(1)
        exp2 = compliance.exportar_datos_usuario(2)

        # Hashes deben ser diferentes
        assert exp1["hash_integridad"] != exp2["hash_integridad"]

    def test_generar_recomendaciones(self, compliance):
        """Verifica generación de recomendaciones"""
        recomendaciones = compliance._generar_recomendaciones()

        assert isinstance(recomendaciones, list)
        assert len(recomendaciones) > 0
        assert all(isinstance(r, str) for r in recomendaciones)

    def test_evaluacion_posee_recomendaciones(self, compliance):
        """Verifica que evaluación incluye recomendaciones"""
        evaluacion = compliance.evaluar_cumplimiento()

        assert "recomendaciones" in evaluacion
        assert len(evaluacion["recomendaciones"]) > 0

    def test_reporte_gdpr_es_cacheable(self, compliance):
        """Verifica que reporte GDPR se cachea"""
        reporte1 = compliance.generar_reporte_gdpr(30)
        assert "gdpr" in compliance.ultimos_reportes

        # Generar otro reporte
        reporte2 = compliance.generar_reporte_gdpr(30)
        # El cache debe tener el último reporte
        assert compliance.ultimos_reportes["gdpr"]["periodo"]["dias"] == 30

    def test_evaluar_encriptacion(self, compliance):
        """Verifica evaluación de encriptación"""
        resultado = compliance._evaluar_encriptacion()

        assert resultado["estado"] == "implementado"
        assert "campos_encriptados" in resultado
        assert resultado["algoritmo"] == "AES-256-GCM"
        assert 0 <= resultado["score"] <= 100

    def test_evaluar_politicas_retencion(self, compliance):
        """Verifica evaluación de políticas de retención"""
        resultado = compliance._evaluar_politicas_retencion()

        assert resultado["estado"] == "configurado"
        assert "politicas" in resultado
        assert 0 <= resultado["score"] <= 100

    def test_evaluar_consentimientos(self, compliance):
        """Verifica evaluación de consentimientos"""
        resultado = compliance._evaluar_consentimientos()

        assert resultado["estado"] == "implementado"
        assert "tipos" in resultado
        assert 0 <= resultado["score"] <= 100

    def test_eliminar_usuario_retiene_logs(self, compliance):
        """Verifica que eliminación de usuario retiene logs"""
        resultado = compliance.eliminar_datos_usuario(1)

        # Debe haber datos_retenidos con logs
        assert len(resultado["datos_retenidos"]) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
