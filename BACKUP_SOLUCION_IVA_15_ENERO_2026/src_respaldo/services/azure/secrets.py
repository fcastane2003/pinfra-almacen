"""
Azure Key Vault Service Module
Manages secrets and credentials using Azure Key Vault
"""
import logging
from typing import Optional
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient
from src.config.azure_config import AzureConfig


logger = logging.getLogger(__name__)


class AzureSecretsService:
    """Service for interacting with Azure Key Vault"""

    def __init__(self):
        """Initialize Azure Key Vault client"""
        self.vault_url = AzureConfig.AZURE_KEY_VAULT_URL
        self.client: Optional[SecretClient] = None

        if self.vault_url:
            self._initialize_client()

    def _initialize_client(self) -> None:
        """Initialize Key Vault client"""
        try:
            credential = DefaultAzureCredential()
            self.client = SecretClient(
                vault_url=self.vault_url,
                credential=credential
            )
            logger.info(f"[OK] Azure Key Vault initialized: {self.vault_url}")
        except Exception as e:
            logger.error(f"[*] Key Vault initialization failed: {str(e)}")
            raise

    def get_secret(self, secret_name: str) -> Optional[str]:
        """
        Retrieve secret from Key Vault

        Args:
            secret_name: Name of the secret

        Returns:
            Secret value or None if not found
        """
        if not self.client:
            logger.warning("Azure Key Vault not initialized")
            return None

        try:
            secret = self.client.get_secret(secret_name)
            logger.info(f"[OK] Secret retrieved: {secret_name}")
            return secret.value
        except Exception as e:
            logger.error(f"[*] Get secret failed for {secret_name}: {str(e)}")
            return None

    def set_secret(self, secret_name: str, secret_value: str) -> bool:
        """
        Store secret in Key Vault

        Args:
            secret_name: Name of the secret
            secret_value: Value of the secret

        Returns:
            True if successful, False otherwise
        """
        if not self.client:
            logger.warning("Azure Key Vault not initialized")
            return False

        try:
            self.client.set_secret(secret_name, secret_value)
            logger.info(f"[OK] Secret set: {secret_name}")
            return True
        except Exception as e:
            logger.error(f"[*] Set secret failed for {secret_name}: {str(e)}")
            return False

    def delete_secret(self, secret_name: str) -> bool:
        """
        Delete secret from Key Vault

        Args:
            secret_name: Name of the secret to delete

        Returns:
            True if successful, False otherwise
        """
        if not self.client:
            logger.warning("Azure Key Vault not initialized")
            return False

        try:
            self.client.begin_delete_secret(secret_name).result()
            logger.info(f"[OK] Secret deleted: {secret_name}")
            return True
        except Exception as e:
            logger.error(f"[*] Delete secret failed for {secret_name}: {str(e)}")
            return False

    def list_secrets(self) -> list:
        """
        List all secrets in Key Vault

        Returns:
            List of secret names
        """
        if not self.client:
            logger.warning("Azure Key Vault not initialized")
            return []

        try:
            secrets = self.client.list_properties_of_secrets()
            secret_list = [secret.name for secret in secrets]
            logger.info(f"[OK] Listed {len(secret_list)} secrets")
            return secret_list
        except Exception as e:
            logger.error(f"[*] List secrets failed: {str(e)}")
            return []

    def is_available(self) -> bool:
        """Check if Azure Key Vault is available and configured"""
        return bool(self.client)
