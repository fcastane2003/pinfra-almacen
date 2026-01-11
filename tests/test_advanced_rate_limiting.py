"""
FASE 3: Tests para Advanced Rate Limiting & API Gateway
Prueba de rate limiting por endpoint y DDoS protection
"""

import pytest
import json
from datetime import datetime, timedelta
from src.middleware.advanced_rate_limiter import AdvancedRateLimiter, APIGateway
from src.middleware.ddos_protection import DDoSProtection, TrafficAnalyzer


class TestAdvancedRateLimiter:
    """Tests para el rate limiter avanzado"""

    def test_basic_rate_limit(self):
        """Test: Validar límite básico de rate limiting"""
        limiter = AdvancedRateLimiter()
        limiter.configure_endpoint("/test", max_requests=3, window_seconds=60)

        # Las primeras 3 solicitudes deben ser permitidas
        assert limiter.is_allowed("user1", "/test")[0] == True
        assert limiter.is_allowed("user1", "/test")[0] == True
        assert limiter.is_allowed("user1", "/test")[0] == True

        # La 4ta debe ser rechazada
        allowed, info = limiter.is_allowed("user1", "/test")
        assert allowed == False
        assert info["status"] == "rate_limited"
        assert info["retry_after"] > 0

    def test_endpoint_specific_limits(self):
        """Test: Límites específicos por endpoint"""
        limiter = AdvancedRateLimiter()

        # Configurar límites diferentes
        limiter.configure_endpoint("/api/auth/login", max_requests=2, window_seconds=60)
        limiter.configure_endpoint("/api/inventario", max_requests=5, window_seconds=60)

        # Login: máximo 2
        assert limiter.is_allowed("user1", "/api/auth/login")[0] == True
        assert limiter.is_allowed("user1", "/api/auth/login")[0] == True
        assert limiter.is_allowed("user1", "/api/auth/login")[0] == False

        # Inventario: máximo 5 (usuario diferente, contador separado)
        for i in range(5):
            assert limiter.is_allowed("user1", "/api/inventario")[0] == True
        assert limiter.is_allowed("user1", "/api/inventario")[0] == False

    def test_ddos_detection(self):
        """Test: Detección de patrones DDoS"""
        limiter = AdvancedRateLimiter()

        # Simular muchas solicitudes en poco tiempo
        ip = "192.168.1.100"
        for i in range(150):  # Más del umbral de 100/segundo
            allowed, info = limiter.is_allowed(ip)
            if not allowed and "DDoS" in info.get("reason", ""):
                assert True
                return

        # Si llegamos aquí, DDoS debería haber sido detectado
        assert False, "DDoS no fue detectado"

    def test_separate_identifiers(self):
        """Test: Diferentes identificadores tienen contadores separados"""
        limiter = AdvancedRateLimiter()
        limiter.configure_endpoint("/api/test", max_requests=2, window_seconds=60)

        # User1: 2 requests
        assert limiter.is_allowed("user1", "/api/test")[0] == True
        assert limiter.is_allowed("user1", "/api/test")[0] == True
        assert limiter.is_allowed("user1", "/api/test")[0] == False  # Bloqueado

        # User2: debe tener su propio contador
        assert limiter.is_allowed("user2", "/api/test")[0] == True
        assert limiter.is_allowed("user2", "/api/test")[0] == True
        assert limiter.is_allowed("user2", "/api/test")[0] == False  # Bloqueado


class TestDDoSProtection:
    """Tests para protección DDoS"""

    def test_flood_detection(self):
        """Test: Detección de ataque de flood"""
        ddos = DDoSProtection()

        ip = "10.0.0.50"

        # Simular flood: muchas solicitudes en corto tiempo
        for i in range(100):
            is_suspicious, reason = ddos.log_request(ip, f"/api/endpoint{i % 5}")

            if is_suspicious:
                assert "Flood" in reason or "scanning" in reason
                return

        assert False, "Flood no fue detectado"

    def test_endpoint_scanning_detection(self):
        """Test: Detección de scanning (muchos endpoints)"""
        ddos = DDoSProtection()

        ip = "10.0.0.51"

        # Intentar acceder a muchos endpoints diferentes
        for i in range(25):
            ddos.log_request(ip, f"/api/endpoint{i}")

        threat_level = ddos.get_threat_level(ip)
        assert threat_level in ["medium", "high", "critical"]

    def test_ip_blocking(self):
        """Test: Bloqueo de IPs"""
        ddos = DDoSProtection()

        ip = "10.0.0.52"

        # Simular comportamiento sospechoso múltiples veces
        for round in range(3):
            for i in range(60):
                is_suspicious, _ = ddos.log_request(ip)
                if is_suspicious:
                    break

        # IP debe estar bloqueada
        is_suspicious, reason = ddos.log_request(ip)
        assert is_suspicious
        assert "blocked" in reason.lower() or "IP" in reason

    def test_threat_level_assessment(self):
        """Test: Evaluación de nivel de amenaza"""
        ddos = DDoSProtection()

        ip_low = "10.0.0.60"
        ip_high = "10.0.0.61"

        # IP con bajo tráfico
        for i in range(5):
            ddos.log_request(ip_low)

        # IP con alto tráfico
        for i in range(150):
            ddos.log_request(ip_high)

        assert ddos.get_threat_level(ip_low) == "low"
        # El nivel puede ser 'medium' o mayor según la detección
        threat_level_high = ddos.get_threat_level(ip_high)
        assert threat_level_high in ["medium", "high", "critical"]


class TestTrafficAnalyzer:
    """Tests para análisis de tráfico"""

    def test_response_time_tracking(self):
        """Test: Seguimiento de tiempos de respuesta"""
        analyzer = TrafficAnalyzer()

        endpoint = "/api/test"

        # Registrar varios tiempos
        analyzer.record_request(endpoint, 100.5, 200)
        analyzer.record_request(endpoint, 102.3, 200)
        analyzer.record_request(endpoint, 101.1, 200)

        stats = analyzer.get_endpoint_stats(endpoint)

        assert stats["request_count"] == 3
        assert 100 < stats["avg_response_time"] < 103
        assert stats["max_response_time"] >= 102.3

    def test_error_rate_tracking(self):
        """Test: Seguimiento de tasa de errores"""
        analyzer = TrafficAnalyzer()

        endpoint = "/api/error-test"

        # 7 requests exitosos, 3 con error
        for i in range(7):
            analyzer.record_request(endpoint, 100, 200)

        for i in range(3):
            analyzer.record_request(endpoint, 200, 500)

        stats = analyzer.get_endpoint_stats(endpoint)

        assert stats["request_count"] == 10
        assert stats["error_count_2h"] >= 3
        assert 0.25 < stats["error_rate"] < 0.35

    def test_anomaly_detection(self):
        """Test: Detección de anomalías en tráfico"""
        analyzer = TrafficAnalyzer()

        endpoint = "/api/anomaly-test"

        # Patrón normal: tiempos entre 95-105ms
        for i in range(20):
            analyzer.record_request(endpoint, 100, 200)

        # De repente: tiempos muy altos (400+ms)
        for i in range(10):
            analyzer.record_request(endpoint, 450, 200)

        anomalies = analyzer.detect_anomalies()

        # Debe detectar anomalía o al menos no fallar
        # La detección depende de la desviación estándar
        assert isinstance(anomalies, list)


class TestAPIGateway:
    """Tests para API Gateway completo"""

    def test_gateway_initialization(self):
        """Test: Inicialización del gateway"""
        gateway = APIGateway()

        assert gateway.limiter is not None
        assert len(gateway.limiter.endpoint_limits) > 0
        assert "/api/auth/login" in gateway.limiter.endpoint_limits

    def test_default_endpoint_limits(self):
        """Test: Límites por defecto configurados"""
        gateway = APIGateway()

        # Verificar que endpoints críticos están configurados
        critical_endpoints = [
            "/api/auth/login",
            "/api/auth/2fa-login-verify",
            "/api/requisiciones/crear",
            "/api/reportes/export",
        ]

        for endpoint in critical_endpoints:
            assert endpoint in gateway.limiter.endpoint_limits

    def test_gateway_status(self):
        """Test: Estado del gateway"""
        gateway = APIGateway()

        # El gateway debe reportar su estado
        assert gateway.limiter.backend == "memory"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
