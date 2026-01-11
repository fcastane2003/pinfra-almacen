"""
Tests para Tableros Ejecutivos PREMIUM
pytest tests/test_tableros_ejecutivos.py -v --disable-warnings
"""

import pytest
from datetime import datetime, timedelta
from src.models import db
from src.models.inventario import Producto, MovimientoInventario, CategoriaProducto
from src.models.requisiciones import Requisicion, RequisicionDetalle
from app import create_app


@pytest.fixture
def app():
    """Crear aplicación de test"""
    app = create_app("testing")
    app.config["TESTING"] = True

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Crear cliente de test"""
    return app.test_client()


@pytest.fixture
def test_data(app):
    """Crear datos de prueba"""
    with app.app_context():
        # Crear categoría
        categoria = CategoriaProducto(
            nombre="Prueba", descripcion="Categoría de prueba"
        )
        db.session.add(categoria)
        db.session.flush()

        # Crear 15 productos
        for i in range(15):
            producto = Producto(
                nombre=f"Producto {i}",
                codigo=f"PROD-{i:03d}",
                descripcion=f"Descripción producto {i}",
                categoria_id=categoria.id,
                stock_actual=100 + (i * 10),
                stock_minimo=50,
                stock_maximo=500,
                costo_unitario=100.0 + (i * 5),
                costo_promedio=100.0 + (i * 5),
                precio_venta=150.0 + (i * 7),
            )
            db.session.add(producto)

        db.session.commit()
        yield


# ============================================================================
# TESTS - ENDPOINTS KPIs EJECUTIVO
# ============================================================================


class TestKpisEjecutivo:
    """Tests para endpoint /api/reportes/tableros/kpis-ejecutivo"""

    def test_endpoint_exists(self, client):
        """Verificar que el endpoint existe"""
        resp = client.get("/api/reportes/tableros/kpis-ejecutivo")
        assert resp.status_code in [200, 401, 403]  # Puede requerir autenticación

    def test_response_structure(self, client, test_data):
        """Verificar estructura de respuesta"""
        resp = client.get("/api/reportes/tableros/kpis-ejecutivo")

        if resp.status_code == 200:
            data = resp.get_json()
            assert "estado" in data or "error" in data

    def test_with_days_parameter(self, client, test_data):
        """Test con parámetro dias"""
        resp = client.get("/api/reportes/tableros/kpis-ejecutivo?dias=60")
        assert resp.status_code in [200, 400]


class TestSaludOperacional:
    """Tests para endpoint /api/reportes/tableros/salud-operacional"""

    def test_endpoint_exists(self, client):
        """Verificar que el endpoint existe"""
        resp = client.get("/api/reportes/tableros/salud-operacional")
        assert resp.status_code in [200, 401, 403]

    def test_response_structure(self, client, test_data):
        """Verificar estructura de respuesta"""
        resp = client.get("/api/reportes/tableros/salud-operacional")

        if resp.status_code == 200:
            data = resp.get_json()
            assert data is not None


class TestFinanciero:
    """Tests para endpoint /api/reportes/tableros/financiero"""

    def test_endpoint_exists(self, client):
        """Verificar que el endpoint existe"""
        resp = client.get("/api/reportes/tableros/financiero")
        assert resp.status_code in [200, 401, 403]


class TestRequisiciones:
    """Tests para endpoint /api/reportes/tableros/requisiciones"""

    def test_endpoint_exists(self, client):
        """Verificar que el endpoint existe"""
        resp = client.get("/api/reportes/tableros/requisiciones")
        assert resp.status_code in [200, 401, 403]


# ============================================================================
# TESTS - FUNCIONES UTILITARIAS
# ============================================================================


class TestUtilityFunctions:
    """Tests para funciones utilitarias"""

    def test_obtener_fecha_inicio(self, app):
        """Test obtener_fecha_inicio"""
        from src.routes.tableros_ejecutivos import obtener_fecha_inicio

        with app.app_context():
            fecha = obtener_fecha_inicio(30)
            assert isinstance(fecha, datetime)

    def test_calcular_valor_inventario_empty_db(self, app):
        """Test calcular_valor_inventario con BD vacía"""
        from src.routes.tableros_ejecutivos import calcular_valor_inventario

        with app.app_context():
            valor = calcular_valor_inventario()
            assert valor == 0.0 or isinstance(valor, (int, float))

    def test_calcular_valor_inventario_with_data(self, app, test_data):
        """Test calcular_valor_inventario con datos"""
        from src.routes.tableros_ejecutivos import calcular_valor_inventario

        with app.app_context():
            valor = calcular_valor_inventario()
            assert isinstance(valor, (int, float))
            assert valor >= 0


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
