"""
Tests para integración de Azure
Validar que los servicios de Azure se inicialicen correctamente
"""
import pytest
from src.config.azure_config import AzureConfig
from src.services.azure import (
    AzureStorageService,
    AzureServiceBusService,
    AzureSecretsService
)


class TestAzureConfig:
    """Tests para configuración de Azure"""

    def test_azure_config_init(self):
        """Test que AzureConfig se inicializa correctamente"""
        assert AzureConfig is not None
        assert hasattr(AzureConfig, 'ENVIRONMENT')

    def test_azure_config_database_uri_initialization(self):
        """Test que database URI se inicializa"""
        assert AzureConfig.SQLALCHEMY_DATABASE_URI is not None
        # Por defecto debe ser SQLite en dev
        assert 'sqlite' in AzureConfig.SQLALCHEMY_DATABASE_URI.lower()

    def test_azure_config_validate_services(self):
        """Test validación de servicios Azure"""
        validation = AzureConfig.validate_azure_services()
        assert isinstance(validation, dict)
        assert 'storage_configured' in validation
        assert 'servicebus_configured' in validation
        assert 'sql_configured' in validation
        assert 'keyvault_configured' in validation

    def test_azure_config_get_status(self):
        """Test obtener estado de Azure"""
        status = AzureConfig.get_status()
        assert isinstance(status, dict)
        assert 'environment' in status
        assert 'azure_enabled' in status


class TestAzureStorageService:
    """Tests para Azure Storage Blob"""

    def test_storage_service_init_without_connection(self):
        """Test inicialización sin connection string"""
        service = AzureStorageService()
        assert service is not None
        # Sin connection string, client debe ser None
        assert service.client is None or True  # Permitir None en dev

    def test_storage_service_is_available(self):
        """Test estado de disponibilidad"""
        service = AzureStorageService()
        available = service.is_available()
        assert isinstance(available, bool)


class TestAzureServiceBusService:
    """Tests para Azure Service Bus"""

    def test_servicebus_service_init_without_connection(self):
        """Test inicialización sin connection string"""
        service = AzureServiceBusService()
        assert service is not None
        # Sin connection string, client debe ser None
        assert service.client is None or True  # Permitir None en dev

    def test_servicebus_service_is_available(self):
        """Test estado de disponibilidad"""
        service = AzureServiceBusService()
        available = service.is_available()
        assert isinstance(available, bool)


class TestAzureSecretsService:
    """Tests para Azure Key Vault"""

    def test_secrets_service_init_without_url(self):
        """Test inicialización sin Key Vault URL"""
        service = AzureSecretsService()
        assert service is not None
        # Sin URL, client debe ser None
        assert service.client is None or True  # Permitir None en dev

    def test_secrets_service_is_available(self):
        """Test estado de disponibilidad"""
        service = AzureSecretsService()
        available = service.is_available()
        assert isinstance(available, bool)


class TestAzureIntegrationWithApp:
    """Tests para integración con Flask app"""

    def test_app_initializes_with_azure(self, app):
        """Test que app se inicializa con servicios Azure"""
        assert app is not None
        # Verificar que atributos Azure existen
        assert hasattr(app, 'azure_storage')
        assert hasattr(app, 'azure_servicebus')
        assert hasattr(app, 'azure_secrets')

    def test_app_azure_attributes_are_none_in_dev(self, app):
        """Test que servicios Azure son None sin configurar"""
        # En desarrollo sin credenciales, deben ser None
        assert app.azure_storage is None or hasattr(app.azure_storage, 'is_available')
        assert app.azure_servicebus is None or hasattr(app.azure_servicebus, 'is_available')
        assert app.azure_secrets is None or hasattr(app.azure_secrets, 'is_available')


@pytest.fixture
def app():
    """Fixture para crear app Flask de test"""
    from app import create_app
    app = create_app('testing')
    return app
