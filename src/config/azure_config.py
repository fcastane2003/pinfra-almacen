"""
Azure Configuration Module
Manages Azure service configurations and credentials from environment variables
"""
import os
from typing import Optional


class AzureConfig:
    """Configuration for Azure services"""

    # Azure Storage Blob
    AZURE_STORAGE_CONNECTION_STRING: Optional[str] = os.getenv(
        'AZURE_STORAGE_CONNECTION_STRING'
    )
    AZURE_STORAGE_ACCOUNT_NAME: Optional[str] = os.getenv(
        'AZURE_STORAGE_ACCOUNT_NAME'
    )
    AZURE_STORAGE_ACCOUNT_KEY: Optional[str] = os.getenv(
        'AZURE_STORAGE_ACCOUNT_KEY'
    )
    AZURE_STORAGE_CONTAINER_NAME: str = os.getenv(
        'AZURE_STORAGE_CONTAINER_NAME',
        'almacen-pinfra-storage'
    )

    # Azure Service Bus
    AZURE_SERVICE_BUS_CONNECTION_STRING: Optional[str] = os.getenv(
        'AZURE_SERVICE_BUS_CONNECTION_STRING'
    )
    AZURE_SERVICE_BUS_QUEUE_NAME: str = os.getenv(
        'AZURE_SERVICE_BUS_QUEUE_NAME',
        'almacen-notifications'
    )

    # Azure SQL Database
    AZURE_SQL_SERVER: Optional[str] = os.getenv('AZURE_SQL_SERVER')
    AZURE_SQL_DATABASE: Optional[str] = os.getenv('AZURE_SQL_DATABASE')
    AZURE_SQL_USER: Optional[str] = os.getenv('AZURE_SQL_USER')
    AZURE_SQL_PASSWORD: Optional[str] = os.getenv('AZURE_SQL_PASSWORD')
    SQLALCHEMY_DATABASE_URI: Optional[str] = None

    # Azure Key Vault
    AZURE_KEY_VAULT_URL: Optional[str] = os.getenv('AZURE_KEY_VAULT_URL')

    # Environment
    ENVIRONMENT: str = os.getenv('ENVIRONMENT', 'development')
    USE_AZURE: bool = os.getenv('USE_AZURE', 'false').lower() == 'true'

    @classmethod
    def init_database_uri(cls) -> None:
        """Initialize SQLAlchemy database URI based on Azure SQL configuration"""
        if cls.USE_AZURE and all([
            cls.AZURE_SQL_SERVER,
            cls.AZURE_SQL_DATABASE,
            cls.AZURE_SQL_USER,
            cls.AZURE_SQL_PASSWORD
        ]):
            # Azure SQL connection string format
            driver = 'ODBC Driver 17 for SQL Server'
            cls.SQLALCHEMY_DATABASE_URI = (
                f'mssql+pyodbc://'
                f'{cls.AZURE_SQL_USER}:{cls.AZURE_SQL_PASSWORD}@'
                f'{cls.AZURE_SQL_SERVER}:1433/'
                f'{cls.AZURE_SQL_DATABASE}?'
                f'driver={driver}&TrustServerCertificate=yes'
            )
        else:
            # Fallback to SQLite for development
            cls.SQLALCHEMY_DATABASE_URI = 'sqlite:///almacen_pinfra.db'

    @classmethod
    def validate_azure_services(cls) -> dict:
        """Validate Azure service configuration"""
        validation_results = {
            'storage_configured': bool(cls.AZURE_STORAGE_CONNECTION_STRING),
            'servicebus_configured': bool(cls.AZURE_SERVICE_BUS_CONNECTION_STRING),
            'sql_configured': all([
                cls.AZURE_SQL_SERVER,
                cls.AZURE_SQL_DATABASE,
                cls.AZURE_SQL_USER,
                cls.AZURE_SQL_PASSWORD
            ]),
            'keyvault_configured': bool(cls.AZURE_KEY_VAULT_URL),
            'azure_enabled': cls.USE_AZURE
        }
        return validation_results

    @classmethod
    def get_status(cls) -> dict:
        """Get current Azure configuration status"""
        return {
            'environment': cls.ENVIRONMENT,
            'azure_enabled': cls.USE_AZURE,
            'storage_account': cls.AZURE_STORAGE_ACCOUNT_NAME or 'Not configured',
            'sql_server': cls.AZURE_SQL_SERVER or 'Not configured',
            'keyvault_url': cls.AZURE_KEY_VAULT_URL or 'Not configured',
        }


# Initialize database URI on module load
AzureConfig.init_database_uri()
