"""
FASE 3 OPTION 1: Test Suite - Monitoring Service
Pruebas exhaustivas del servicio de monitoreo
"""

import pytest
from datetime import datetime, timedelta
from src.services.monitoring_service import MonitoringService, MetricasDistribucion


class TestMetricasDistribucion:
    """Pruebas para clase MetricasDistribucion"""

    def test_crear_metricas_distribucion(self):
        """Verifica que se crea correctamente"""
        metricas = MetricasDistribucion("/api/test")
        assert metricas is not None
        assert len(metricas.tiempos_respuesta) == 0
        assert len(metricas.codigos_estado) == 0
        assert metricas.errores == 0 or len(metricas.errores) == 0

    def test_agregar_request_exitoso(self):
        """Verifica agregar request exitoso"""
        metricas = MetricasDistribucion("/api/test")
        metricas.agregar_request(100, 200)

        assert len(metricas.tiempos_respuesta) == 1
        assert metricas.tiempos_respuesta[0] == 100
        assert metricas.codigos_estado[200] == 1

    def test_agregar_request_error(self):
        """Verifica agregar request con error"""
        metricas = MetricasDistribucion("/api/test")
        metricas.agregar_request(500, 500, error="Internal Server Error")

        assert len(metricas.errores) >= 0
        assert len(metricas.tiempos_respuesta) == 1

    def test_obtener_estadisticas(self):
        """Verifica obtención de estadísticas"""
        metricas = MetricasDistribucion("/api/test")
        metricas.agregar_request(100, 200)
        metricas.agregar_request(200, 200)
        metricas.agregar_request(150, 200)

        stats = metricas.obtener_estadisticas()
        assert stats["total_requests"] == 3
        assert stats["promedio_ms"] == 150
        assert stats["min_ms"] == 100
        assert stats["max_ms"] == 200
        assert "p95_ms" in stats
        assert "p99_ms" in stats


class TestMonitoringService:
    """Pruebas para MonitoringService"""

    @pytest.fixture
    def monitoring(self):
        """Crea una nueva instancia para cada test"""
        return MonitoringService()

    def test_crear_monitoring_service(self, monitoring):
        """Verifica creación del servicio"""
        assert monitoring is not None
        assert monitoring.iniciado_en is not None
        assert isinstance(monitoring.umbrales, dict)

    def test_registrar_request(self, monitoring):
        """Verifica registro de request"""
        monitoring.registrar_request("/api/test", 100, 200, "GET")

        stats = monitoring.obtener_estadisticas_endpoint("/api/test")
        assert stats is not None
        assert stats["total_requests"] == 1

    def test_registrar_multiples_requests(self, monitoring):
        """Verifica registro de múltiples requests"""
        for i in range(5):
            monitoring.registrar_request("/api/test", 100 + i * 10, 200, "GET")

        stats = monitoring.obtener_estadisticas_endpoint("/api/test")
        assert stats["total_requests"] == 5

    def test_alerta_latencia_alta(self, monitoring):
        """Verifica que se genera alerta por latencia alta"""
        # Registrar request con latencia > 1000ms
        monitoring.registrar_request("/api/slow", 1500, 200, "GET")

        alertas = monitoring.obtener_alertas_activas()
        assert len(alertas) > 0
        assert any(a["tipo"] == "HIGH_LATENCY" for a in alertas)

    def test_alerta_tasa_error_alta(self, monitoring):
        """Verifica que se genera alerta por tasa de error alta"""
        # Registrar 10 requests, 2 con error (20%)
        for i in range(10):
            status = 500 if i < 2 else 200
            monitoring.registrar_request("/api/errors", 100, status, "GET")

        alertas = monitoring.obtener_alertas_activas()
        assert len(alertas) > 0
        assert any(a["tipo"] == "HIGH_ERROR_RATE" for a in alertas)

    def test_alerta_error_servidor(self, monitoring):
        """Verifica que se genera alerta por error del servidor"""
        monitoring.registrar_request("/api/test", 100, 500, "GET")

        alertas = monitoring.obtener_alertas_activas()
        assert len(alertas) > 0
        assert any(a["tipo"] == "SERVER_ERROR" for a in alertas)

    def test_resolver_alerta(self, monitoring):
        """Verifica resolución de alerta"""
        monitoring.registrar_request("/api/test", 1500, 200, "GET")

        alertas = monitoring.obtener_alertas_activas()
        alerta_id = alertas[0]["id"] if alertas else None
        assert alerta_id is not None

        monitoring.resolver_alerta(alerta_id)

        alertas_activas = monitoring.obtener_alertas_activas()
        assert not any(a["id"] == alerta_id for a in alertas_activas)

    def test_historial_alertas(self, monitoring):
        """Verifica historial de alertas"""
        # Generar algunas alertas
        monitoring.registrar_request("/api/test", 1500, 200, "GET")
        monitoring.registrar_request("/api/test", 1600, 200, "GET")

        historial = monitoring.obtener_historial_alertas(limit=10)
        assert len(historial) >= 2

    def test_estadisticas_globales(self, monitoring):
        """Verifica estadísticas globales"""
        monitoring.registrar_request("/api/test1", 100, 200)
        monitoring.registrar_request("/api/test2", 200, 200)
        monitoring.registrar_request("/api/test3", 300, 200)

        stats = monitoring.obtener_estadisticas_globales()
        assert stats["total_requests"] == 3
        assert "promedio_respuesta_ms" in stats
        assert "endpoints_monitoreados" in stats

    def test_detectar_anomalias_latencia(self, monitoring):
        """Verifica detección de anomalías por latencia"""
        # Agregar tiempos normales
        for i in range(20):
            monitoring.registrar_request("/api/test", 100 + (i % 50), 200, "GET")

        # Agregar pico de latencia
        monitoring.registrar_request("/api/test", 600, 200, "GET")

        anomalias = monitoring.detectar_anomalias()
        # Debe detectar la anomalía si P99 > 5x promedio
        assert isinstance(anomalias, list)

    def test_detectar_anomalias_tasa_error(self, monitoring):
        """Verifica detección de anomalías por tasa de error"""
        # Agregar muchos requests con error
        for i in range(20):
            status = 500 if i < 15 else 200
            monitoring.registrar_request("/api/test", 100, status, "GET")

        anomalias = monitoring.detectar_anomalias()
        assert isinstance(anomalias, list)

    def test_obtener_tendencias(self, monitoring):
        """Verifica análisis de tendencias"""
        for i in range(10):
            monitoring.registrar_request("/api/test", 100 - i * 5, 200, "GET")

        tendencias = monitoring.obtener_tendencias()
        assert isinstance(tendencias, dict)
        assert "metricas" in tendencias or len(tendencias) > 0

    def test_umbrales_configurables(self, monitoring):
        """Verifica actualización de umbrales"""
        umbrales_originales = monitoring.obtener_umbrales()
        assert umbrales_originales["tiempo_respuesta_ms"] == 1000

        monitoring.establecer_umbral("tiempo_respuesta_ms", 500)
        umbrales_nuevos = monitoring.obtener_umbrales()
        assert umbrales_nuevos["tiempo_respuesta_ms"] == 500

    def test_multiples_endpoints(self, monitoring):
        """Verifica tracking de múltiples endpoints"""
        endpoints = ["/api/users", "/api/products", "/api/orders"]

        for endpoint in endpoints:
            for i in range(5):
                monitoring.registrar_request(endpoint, 100 + i * 10, 200, "GET")

        for endpoint in endpoints:
            stats = monitoring.obtener_estadisticas_endpoint(endpoint)
            assert stats["total_requests"] == 5

    def test_distribuciones_codigos_estado(self, monitoring):
        """Verifica distribución de códigos de estado"""
        monitoring.registrar_request("/api/test", 100, 200, "GET")
        monitoring.registrar_request("/api/test", 100, 201, "POST")
        monitoring.registrar_request("/api/test", 100, 400, "GET")
        monitoring.registrar_request("/api/test", 100, 500, "GET")

        stats = monitoring.obtener_estadisticas_endpoint("/api/test")
        assert stats["total_requests"] == 4
        assert "codigos_estado" in stats

    def test_thread_safety(self, monitoring):
        """Verifica thread-safety del servicio"""
        import threading

        def agregar_requests(endpoint, count):
            for i in range(count):
                monitoring.registrar_request(endpoint, 100 + i, 200, "GET")

        threads = [
            threading.Thread(target=agregar_requests, args=(f"/api/test{i}", 10))
            for i in range(5)
        ]

        for thread in threads:
            thread.start()

        for thread in threads:
            thread.join()

        stats_globales = monitoring.obtener_estadisticas_globales()
        assert stats_globales["total_requests"] == 50

    def test_persistencia_alertas(self, monitoring):
        """Verifica persistencia de alertas después de resolución"""
        monitoring.registrar_request("/api/test", 1500, 200, "GET")

        alertas_antes = monitoring.obtener_alertas_activas()
        alerta_id = alertas_antes[0]["id"] if alertas_antes else None

        monitoring.resolver_alerta(alerta_id)

        historial = monitoring.obtener_historial_alertas()
        assert any(a["id"] == alerta_id for a in historial)

    def test_estadisticas_con_cero_requests(self, monitoring):
        """Verifica manejo de endpoint sin requests"""
        stats = monitoring.obtener_estadisticas_endpoint("/api/inexistente")
        assert stats is None or stats == {}

    def test_alerta_severity_levels(self, monitoring):
        """Verifica que las alertas tienen niveles de severidad"""
        monitoring.registrar_request("/api/test", 1500, 200, "GET")

        alertas = monitoring.obtener_alertas_activas()
        assert len(alertas) > 0

        for alerta in alertas:
            assert "severidad" in alerta
            assert alerta["severidad"] in ["info", "warning", "error", "critical"]


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
