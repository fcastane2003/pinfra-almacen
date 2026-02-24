"""
Azure Service Bus Module
Handles async messaging using Azure Service Bus
"""
import logging
from typing import Optional
from azure.servicebus import ServiceBusClient, ServiceBusMessage
from src.config.azure_config import AzureConfig


logger = logging.getLogger(__name__)


class AzureServiceBusService:
    """Service for interacting with Azure Service Bus"""

    def __init__(self):
        """Initialize Azure Service Bus client"""
        self.connection_string = AzureConfig.AZURE_SERVICE_BUS_CONNECTION_STRING
        self.queue_name = AzureConfig.AZURE_SERVICE_BUS_QUEUE_NAME
        self.client: Optional[ServiceBusClient] = None

        if self.connection_string:
            self._initialize_client()

    def _initialize_client(self) -> None:
        """Initialize Service Bus client"""
        try:
            self.client = ServiceBusClient.from_connection_string(
                self.connection_string
            )
            logger.info(f"[OK] Azure Service Bus initialized: {self.queue_name}")
        except Exception as e:
            logger.error(f"[*] Service Bus initialization failed: {str(e)}")
            raise

    def send_message(
        self,
        message_body: str,
        queue_name: Optional[str] = None
    ) -> bool:
        """
        Send message to Service Bus queue

        Args:
            message_body: Content of the message
            queue_name: Target queue name (uses default if not specified)

        Returns:
            True if successful, False otherwise
        """
        if not self.client:
            logger.warning("Azure Service Bus not initialized")
            return False

        queue_name = queue_name or self.queue_name

        try:
            with self.client.get_queue_sender(queue_name) as sender:
                message = ServiceBusMessage(message_body)
                sender.send_messages(message)
                logger.info(f"[OK] Message sent to {queue_name}")
                return True
        except Exception as e:
            logger.error(f"[*] Send message failed: {str(e)}")
            return False

    def receive_message(
        self,
        queue_name: Optional[str] = None,
        max_wait_time: int = 5
    ) -> Optional[str]:
        """
        Receive message from Service Bus queue

        Args:
            queue_name: Source queue name (uses default if not specified)
            max_wait_time: Maximum wait time in seconds

        Returns:
            Message body or None if no message received
        """
        if not self.client:
            logger.warning("Azure Service Bus not initialized")
            return None

        queue_name = queue_name or self.queue_name

        try:
            with self.client.get_queue_receiver(
                queue_name,
                max_wait_time=max_wait_time
            ) as receiver:
                messages = receiver.receive_messages()
                if messages:
                    message = messages[0]
                    message_body = str(message)
                    receiver.complete_message(message)
                    logger.info(f"[OK] Message received from {queue_name}")
                    return message_body
                return None
        except Exception as e:
            logger.error(f"[*] Receive message failed: {str(e)}")
            return None

    def receive_batch(
        self,
        queue_name: Optional[str] = None,
        max_messages: int = 10,
        max_wait_time: int = 5
    ) -> list:
        """
        Receive batch of messages from queue

        Args:
            queue_name: Source queue name
            max_messages: Maximum messages to receive
            max_wait_time: Maximum wait time in seconds

        Returns:
            List of message bodies
        """
        if not self.client:
            logger.warning("Azure Service Bus not initialized")
            return []

        queue_name = queue_name or self.queue_name

        try:
            with self.client.get_queue_receiver(
                queue_name,
                max_wait_time=max_wait_time
            ) as receiver:
                messages = receiver.receive_messages(max_messages=max_messages)
                message_list = []
                for message in messages:
                    message_list.append(str(message))
                    receiver.complete_message(message)
                logger.info(f"[OK] Received {len(message_list)} messages")
                return message_list
        except Exception as e:
            logger.error(f"[*] Receive batch failed: {str(e)}")
            return []

    def is_available(self) -> bool:
        """Check if Azure Service Bus is available and configured"""
        return bool(self.client)
