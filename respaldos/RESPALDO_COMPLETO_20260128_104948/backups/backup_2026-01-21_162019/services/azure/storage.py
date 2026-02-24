"""
Azure Storage Blob Service Module
Handles file uploads, downloads, and management using Azure Blob Storage
"""
import logging
from typing import Optional, List, BinaryIO
from azure.storage.blob import BlobServiceClient, BlobClient, ContainerClient
from src.config.azure_config import AzureConfig


logger = logging.getLogger(__name__)


class AzureStorageService:
    """Service for interacting with Azure Blob Storage"""

    def __init__(self):
        """Initialize Azure Storage Blob client"""
        self.connection_string = AzureConfig.AZURE_STORAGE_CONNECTION_STRING
        self.container_name = AzureConfig.AZURE_STORAGE_CONTAINER_NAME
        self.client: Optional[BlobServiceClient] = None
        self.container_client: Optional[ContainerClient] = None

        if self.connection_string:
            self._initialize_client()

    def _initialize_client(self) -> None:
        """Initialize Blob Storage client"""
        try:
            self.client = BlobServiceClient.from_connection_string(
                self.connection_string
            )
            self.container_client = self.client.get_container_client(
                self.container_name
            )
            logger.info(
                f"[OK] Azure Storage initialized: {self.container_name}"
            )
        except Exception as e:
            logger.error(f"[*] Azure Storage initialization failed: {str(e)}")
            raise

    def upload_file(
        self,
        file_name: str,
        file_content: BinaryIO,
        overwrite: bool = True
    ) -> Optional[str]:
        """
        Upload file to Azure Blob Storage

        Args:
            file_name: Name of the blob
            file_content: File content (bytes or file-like object)
            overwrite: Whether to overwrite existing blob

        Returns:
            Blob URL or None if failed
        """
        if not self.container_client:
            logger.warning("Azure Storage not initialized")
            return None

        try:
            blob_client = self.container_client.upload_blob(
                file_name,
                file_content,
                overwrite=overwrite
            )
            blob_url = blob_client.url
            logger.info(f"[OK] File uploaded: {file_name}")
            return blob_url
        except Exception as e:
            logger.error(f"[*] Upload failed for {file_name}: {str(e)}")
            return None

    def download_file(self, file_name: str) -> Optional[bytes]:
        """
        Download file from Azure Blob Storage

        Args:
            file_name: Name of the blob to download

        Returns:
            File content in bytes or None if failed
        """
        if not self.container_client:
            logger.warning("Azure Storage not initialized")
            return None

        try:
            blob_client = self.container_client.get_blob_client(file_name)
            download_stream = blob_client.download_blob()
            content = download_stream.readall()
            logger.info(f"[OK] File downloaded: {file_name}")
            return content
        except Exception as e:
            logger.error(f"[*] Download failed for {file_name}: {str(e)}")
            return None

    def list_files(self, prefix: str = "") -> List[str]:
        """
        List files in container

        Args:
            prefix: Filter blobs by name prefix

        Returns:
            List of blob names
        """
        if not self.container_client:
            logger.warning("Azure Storage not initialized")
            return []

        try:
            blobs = self.container_client.list_blobs(name_starts_with=prefix)
            file_list = [blob.name for blob in blobs]
            logger.info(f"[OK] Listed {len(file_list)} files")
            return file_list
        except Exception as e:
            logger.error(f"[*] List files failed: {str(e)}")
            return []

    def delete_file(self, file_name: str) -> bool:
        """
        Delete file from Azure Blob Storage

        Args:
            file_name: Name of the blob to delete

        Returns:
            True if successful, False otherwise
        """
        if not self.container_client:
            logger.warning("Azure Storage not initialized")
            return False

        try:
            self.container_client.delete_blob(file_name)
            logger.info(f"[OK] File deleted: {file_name}")
            return True
        except Exception as e:
            logger.error(f"[*] Delete failed for {file_name}: {str(e)}")
            return False

    def get_blob_url(self, file_name: str) -> Optional[str]:
        """
        Get URL for a blob

        Args:
            file_name: Name of the blob

        Returns:
            Blob URL or None if failed
        """
        if not self.container_client:
            logger.warning("Azure Storage not initialized")
            return None

        try:
            blob_client = self.container_client.get_blob_client(file_name)
            return blob_client.url
        except Exception as e:
            logger.error(f"[*] Get URL failed for {file_name}: {str(e)}")
            return None

    def is_available(self) -> bool:
        """Check if Azure Storage is available and configured"""
        return bool(self.client and self.container_client)
