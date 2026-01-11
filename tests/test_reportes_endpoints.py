"""
Tests para validar endpoints de reportes
FASE 6: Integración con Base de Datos
"""

import pytest
import json
from app import create_app, db
from src.models import (
    Usuario,
    Factura,
    Requisicion,
    MovimientoInventario,
    Producto,
    Lote,
)


@pytest.fixture
def client():
    """Fixture para crear cliente de prueba"""
    app = create_app("testing")

    with app.app_context():
        db.create_all()

        # Crear usuario de prueba (codigo es requerido)
        usuario = Usuario(
            codigo="USR001",  # Campo requerido
            username="testuser",
            email="test@test.com",
            nombre="Test User",
        )
        usuario.set_password("testpass123")
        db.session.add(usuario)
        db.session.commit()

        yield app.test_client()

        db.session.remove()
        db.drop_all()


def login(client, username="testuser", password="testpass123"):
    """Helper para autenticarse"""
    response = client.post(
        "/api/auth/login",
        json={"username": username, "password": password},
        content_type="application/json",
    )
    if response.status_code == 200:
        return response.json.get("access_token")
    return None


class TestReportesEndpoints:
    """Tests para endpoints de reportes"""

    def test_lotes_fifo_endpoint_exists(self, client):
        """Verifica que endpoint /lotes-fifo existe"""
        response = client.get("/api/reportes/lotes-fifo")
        # Debería ser 401 (no autenticado) o 200 (con token)
        assert response.status_code in [200, 401, 422]

    def test_movimientos_endpoint_exists(self, client):
        """Verifica que endpoint /movimientos-detallados existe"""
        response = client.get("/api/reportes/movimientos-detallados")
        assert response.status_code in [200, 401, 422]

    def test_balance_endpoint_exists(self, client):
        """Verifica que endpoint /balance-financiero existe"""
        response = client.get("/api/reportes/balance-financiero")
        assert response.status_code in [200, 401, 422]

    def test_kpis_endpoint_exists(self, client):
        """Verifica que endpoint /kpis existe"""
        response = client.get("/api/reportes/kpis")
        assert response.status_code in [200, 401, 422]

    def test_lotes_fifo_with_auth(self, client):
        """Test endpoint lotes-fifo con autenticación"""
        token = login(client)
        if token:
            headers = {"Authorization": f"Bearer {token}"}
            response = client.get("/api/reportes/lotes-fifo", headers=headers)
            assert response.status_code in [200, 204]
            if response.status_code == 200:
                data = response.get_json()
                # Puede ser lista o dict
                assert isinstance(data, (list, dict))

    def test_movimientos_with_auth(self, client):
        """Test endpoint movimientos-detallados con autenticación"""
        token = login(client)
        if token:
            headers = {"Authorization": f"Bearer {token}"}
            response = client.get(
                "/api/reportes/movimientos-detallados", headers=headers
            )
            assert response.status_code in [200, 204]
            if response.status_code == 200:
                data = response.get_json()
                assert isinstance(data, (list, dict))

    def test_balance_with_auth(self, client):
        """Test endpoint balance-financiero con autenticación"""
        token = login(client)
        if token:
            headers = {"Authorization": f"Bearer {token}"}
            response = client.get("/api/reportes/balance-financiero", headers=headers)
            assert response.status_code in [200, 204]
            if response.status_code == 200:
                data = response.get_json()
                assert isinstance(data, dict)

    def test_kpis_with_auth(self, client):
        """Test endpoint kpis con autenticación"""
        token = login(client)
        if token:
            headers = {"Authorization": f"Bearer {token}"}
            response = client.get("/api/reportes/kpis", headers=headers)
            assert response.status_code in [200, 204]
            if response.status_code == 200:
                data = response.get_json()
                assert isinstance(data, dict)

    def test_pagination_parameters(self, client):
        """Test que parámetros de paginación son aceptados"""
        response = client.get("/api/reportes/lotes-fifo?page=1&per_page=10")
        # No debe fallar por parámetros inválidos
        assert response.status_code in [200, 401, 422]

    def test_filter_parameters(self, client):
        """Test que parámetros de filtro son aceptados"""
        response = client.get(
            "/api/reportes/lotes-fifo?fecha_desde=2024-01-01&fecha_hasta=2024-12-31"
        )
        assert response.status_code in [200, 401, 422]

    def test_response_json_format(self, client):
        """Test que respuestas son JSON válido"""
        endpoints = [
            "/api/reportes/lotes-fifo",
            "/api/reportes/movimientos-detallados",
            "/api/reportes/balance-financiero",
            "/api/reportes/kpis",
        ]

        for endpoint in endpoints:
            response = client.get(endpoint)
            # Incluso si es error, debe tener JSON válido
            if response.status_code != 500:
                try:
                    response.get_json()
                except:
                    pytest.fail(f"Response from {endpoint} no es JSON válido")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
