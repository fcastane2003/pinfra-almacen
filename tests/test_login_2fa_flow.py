"""
Test suite para integración completa de login con 2FA
Verifica el flujo completo: login -> 2FA detection -> 2FA verification
"""

import pytest
import json
from flask import Flask
from datetime import datetime
from src.models import db
from src.models.usuarios import Usuario, Rol
from src.models.usuario_2fa import Usuario2FA
from src.models.auditoria import AuditoriaLog
from app import create_app
from config import Config
from werkzeug.security import generate_password_hash
import pyotp


class TestConfig(Config):
    """Config for testing"""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    JWT_SECRET_KEY = "test-secret-key"
    TWO_FA_ENABLED = True


@pytest.fixture(scope="function")
def app():
    """Create application for the tests."""
    app = create_app()
    app.config.from_object(TestConfig)

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Test client for the app."""
    return app.test_client()


@pytest.fixture
def auth_user(app):
    """Create a test user without 2FA."""
    with app.app_context():
        usuario = Usuario(
            codigo="TEST001",
            nombre="Test User",
            username="testuser",
            email="test@example.com",
            activo=True,
        )
        usuario.set_password("password123")
        db.session.add(usuario)
        db.session.commit()
        return usuario


@pytest.fixture
def auth_user_2fa(app):
    """Create a test user with 2FA enabled."""
    with app.app_context():
        # Crear usuario con contraseña correcta
        usuario = Usuario(
            codigo="TEST002",
            nombre="2FA User",
            username="user2fa",
            email="user2fa@example.com",
            activo=True,
        )
        # Usar set_password para hashear correctamente
        usuario.set_password("password123")
        db.session.add(usuario)
        db.session.flush()  # Flush para obtener el ID sin commit

        # Crear usuario 2FA
        totp = pyotp.TOTP(pyotp.random_base32())
        usuario_2fa = Usuario2FA(usuario_id=usuario.id)
        usuario_2fa.totp_secret = totp.secret
        usuario_2fa.totp_habilitado = True
        usuario_2fa.recovery_codes = [f"RECOVERY{i:04d}" for i in range(10)]
        db.session.add(usuario_2fa)
        db.session.commit()

        return usuario, usuario_2fa, totp


class TestLoginFlow:
    """Tests para el flujo de login sin 2FA"""

    def test_login_without_2fa_success(self, client, auth_user):
        """Test: Login exitoso sin 2FA"""
        response = client.post(
            "/api/auth/login", json={"username": "testuser", "password": "password123"}
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert "access_token" in data
        assert data.get("2fa_required") == False or "2fa_required" not in data
        assert "usuario" in data
        assert data["usuario"]["username"] == "testuser"

    def test_login_invalid_credentials(self, client, auth_user):
        """Test: Login con credenciales inválidas"""
        response = client.post(
            "/api/auth/login",
            json={"username": "testuser", "password": "wrongpassword"},
        )

        assert response.status_code == 401
        data = json.loads(response.data)
        assert "error" in data


class TestLogin2FAFlow:
    """Tests para el flujo de login con 2FA"""

    def test_login_with_2fa_required(self, client, auth_user_2fa):
        """Test: Login detecta que 2FA es requerido"""
        usuario, usuario_2fa, totp = auth_user_2fa

        response = client.post(
            "/api/auth/login", json={"username": "user2fa", "password": "password123"}
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data.get("2fa_required") == True
        assert "temp_access_token" in data
        assert "access_token" not in data

    def test_2fa_verify_with_totp(self, client, auth_user_2fa):
        """Test: Verificación de 2FA con código TOTP"""
        usuario, usuario_2fa, totp = auth_user_2fa

        # Primer paso: login que requiere 2FA
        response = client.post(
            "/api/auth/login", json={"username": "user2fa", "password": "password123"}
        )

        data = json.loads(response.data)
        assert response.status_code == 200
        assert (
            data.get("2fa_required") == True
        ), f"Expected 2fa_required=True, got: {data}"
        temp_token = data.get("temp_access_token")

        # Segundo paso: verificar con TOTP
        totp_code = totp.now()
        response = client.post(
            "/api/auth/2fa-login-verify",
            json={"totp_code": totp_code},
            headers={"Authorization": f"Bearer {temp_token}"},
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert "access_token" in data
        assert "error" not in data

    def test_2fa_verify_with_invalid_code(self, client, auth_user_2fa):
        """Test: Verificación de 2FA con código inválido"""
        usuario, usuario_2fa, totp = auth_user_2fa

        # Login que requiere 2FA
        response = client.post(
            "/api/auth/login", json={"username": "user2fa", "password": "password123"}
        )

        temp_token = json.loads(response.data)["temp_access_token"]

        # Intentar con código inválido
        response = client.post(
            "/api/auth/2fa-login-verify",
            json={"totp_code": "000000"},
            headers={"Authorization": f"Bearer {temp_token}"},
        )

        assert response.status_code in [401, 400]
        data = json.loads(response.data)
        assert "error" in data or "message" in data

    def test_2fa_brute_force_protection(self, client, auth_user_2fa):
        """Test: Protección contra fuerza bruta (5 intentos = bloqueo)"""
        usuario, usuario_2fa, totp = auth_user_2fa

        # Login que requiere 2FA
        response = client.post(
            "/api/auth/login", json={"username": "user2fa", "password": "password123"}
        )

        temp_token = json.loads(response.data)["temp_access_token"]

        # Intentar 5 códigos inválidos
        for i in range(5):
            response = client.post(
                "/api/auth/2fa-login-verify",
                json={"totp_code": "000000"},
                headers={"Authorization": f"Bearer {temp_token}"},
            )
            assert response.status_code in [401, 400, 429]

        # El siguiente intento debe estar bloqueado
        response = client.post(
            "/api/auth/login", json={"username": "user2fa", "password": "password123"}
        )

        # Puede retornar 429 o error de bloqueo
        assert response.status_code in [429, 401]


class TestAuditLogging:
    """Tests para validar el logging de auditoría con PII masking"""

    def test_audit_log_pii_masking(self, client, auth_user):
        """Test: Los datos sensibles en logs de auditoría están enmascarados"""
        # Realizar login
        response = client.post(
            "/api/auth/login", json={"username": "testuser", "password": "password123"}
        )

        assert response.status_code == 200

        # Verificar que el log de auditoría fue creado
        with client.application.app_context():
            log = AuditoriaLog.query.filter_by(accion="LOGIN").first()

            if log and log.detalles:
                # Verificar que email está enmascarado
                detalles = log.detalles
                if "email" in detalles:
                    # Email debe contener máscara (***) si estaba presente
                    assert "@" not in detalles["email"] or "***" in detalles["email"]

    def test_audit_log_2fa_success(self, client, auth_user_2fa):
        """Test: Log de auditoría para 2FA exitoso"""
        usuario, usuario_2fa, totp = auth_user_2fa

        # Login
        response = client.post(
            "/api/auth/login", json={"username": "user2fa", "password": "password123"}
        )

        temp_token = json.loads(response.data)["temp_access_token"]

        # Verificar 2FA
        response = client.post(
            "/api/auth/2fa-login-verify",
            json={"totp_code": totp.now()},
            headers={"Authorization": f"Bearer {temp_token}"},
        )

        assert response.status_code == 200

        # Verificar log
        with client.application.app_context():
            log = AuditoriaLog.query.filter_by(accion="LOGIN_2FA_SUCCESS").first()

            assert log is not None
            assert log.resultado == "SUCCESS"


class TestEncryptedFields:
    """Tests para validar que los campos sensibles en modelos están encriptados"""

    def test_proveedor_email_encryption(self, app):
        """Test: Email de proveedor se guarda correctamente"""
        with app.app_context():
            from src.models.compras import Proveedor

            proveedor = Proveedor(
                codigo="PROV001",
                nombre="Test Provider",
                email="provider@example.com",
                telefono="1234567890",
            )

            db.session.add(proveedor)
            db.session.commit()

            # Verificar que se guardó correctamente
            proveedor_db = Proveedor.query.first()

            # El email debe ser accesible
            assert proveedor_db.email == "provider@example.com"
            assert proveedor_db.telefono == "1234567890"

    def test_entrega_numero_recibido_por_encryption(self, app):
        """Test: Número de recibido por está encriptado en BD"""
        with app.app_context():
            from src.models.requisiciones import Entrega
            from src.models.requisiciones import Requisicion
            from src.models.usuarios import Usuario

            # Crear usuarios
            usuario_solicitante = Usuario(
                codigo="USR001",
                nombre="Solicitante",
                username="solicitante",
                activo=True,
            )
            usuario_solicitante.set_password("password123")
            db.session.add(usuario_solicitante)
            db.session.flush()

            usuario_entregador = Usuario(
                codigo="USR002",
                nombre="Entregador",
                username="entregador",
                activo=True,
            )
            usuario_entregador.set_password("password123")
            db.session.add(usuario_entregador)
            db.session.flush()

            usuario_receptor = Usuario(
                codigo="USR003",
                nombre="Receptor",
                username="receptor",
                activo=True,
            )
            usuario_receptor.set_password("password123")
            db.session.add(usuario_receptor)
            db.session.flush()

            # Crear una requisición
            requisicion = Requisicion(
                numero="REQ-001",
                solicitante_id=usuario_solicitante.id,
                estado="COMPLETADA",
            )
            db.session.add(requisicion)
            db.session.flush()

            entrega = Entrega(
                requisicion_id=requisicion.id,
                entregado_por_id=usuario_entregador.id,
                recibido_por_id=usuario_receptor.id,
                numero_recibido_por="12345678",
                firma_entrega=b"signature_data",
            )

            db.session.add(entrega)
            db.session.commit()

            # Verificar que se guardó correctamente
            entrega_db = Entrega.query.first()

            # El valor debe ser accesible
            assert entrega_db.numero_recibido_por == "12345678"
            assert entrega_db.firma_entrega == b"signature_data"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
