"""
RabbitMQ Publisher Module
Handles message publishing to RabbitMQ with thread-safe operations
"""
import pika
import time
from threading import Lock
from config.settings import (
    PEER_NAME, RABBITMQ_HOST, RABBITMQ_PORT, RABBITMQ_USER, RABBITMQ_PASS,
    RABBITMQ_EXCHANGE, RABBITMQ_EXCHANGE_TYPE, RABBITMQ_HEARTBEAT, RABBITMQ_BLOCKED_TIMEOUT
)

# Global publisher connection and lock
publisher_connection = None
publisher_channel = None
publisher_lock = Lock()


def create_publisher_connection(app):
    """
    Create a dedicated publisher connection and channel (thread-safe).
    
    Returns:
        bool: True if connection successful, False otherwise
    """
    global publisher_connection, publisher_channel
    with app.app_context():
        try:
            credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
            parameters = pika.ConnectionParameters(
                host=RABBITMQ_HOST,
                port=RABBITMQ_PORT,
                credentials=credentials,
                heartbeat=RABBITMQ_HEARTBEAT,
                blocked_connection_timeout=RABBITMQ_BLOCKED_TIMEOUT
            )

            publisher_connection = pika.BlockingConnection(parameters)
            publisher_channel = publisher_connection.channel()
            publisher_channel.exchange_declare(
                exchange=RABBITMQ_EXCHANGE,
                exchange_type=RABBITMQ_EXCHANGE_TYPE,
                durable=True
            )

            print(f"[{PEER_NAME}] Publisher connection to RabbitMQ established")
            return True

        except Exception as e:
            print(f"[{PEER_NAME}] Failed to create publisher connection: {e}")
            publisher_connection = None
            publisher_channel = None
            return False


def publish_with_retry(exchange: str, body: str, retries: int = 3, delay: float = 0.5) -> bool:
    """
    Publish using the dedicated publisher channel with reconnection attempts.
    
    Args:
        exchange: RabbitMQ exchange name
        body: Message body to publish
        retries: Number of retry attempts
        delay: Delay between retries in seconds
    
    Returns:
        bool: True if publish successful, False otherwise
    """
    global publisher_channel, publisher_connection

    for i in range(retries):
        try:
            with publisher_lock:
                if not publisher_channel or (publisher_connection and publisher_connection.is_closed):
                    if not create_publisher_connection():
                        raise Exception("Publisher connection is not available")

                publisher_channel.basic_publish(
                    exchange=exchange,
                    routing_key='',
                    body=body,
                    properties=pika.BasicProperties(delivery_mode=2)
                )

            return True

        except Exception as e:
            print(f"[{PEER_NAME}] Publish failed (attempt {i+1}/{retries}): {e}")

            with publisher_lock:
                try:
                    if publisher_connection:
                        try:
                            publisher_connection.close()
                        except Exception:
                            pass
                finally:
                    publisher_channel = None
                    publisher_connection = None

            time.sleep(delay)

    return False


def get_publisher_channel():
    """
    Get the current publisher channel (thread-safe).
    
    Returns:
        Channel or None if not connected
    """
    with publisher_lock:
        return publisher_channel


def close_publisher():
    """
    Close the publisher connection (thread-safe).
    """
    global publisher_connection, publisher_channel

    with publisher_lock:
        try:
            if publisher_connection and not publisher_connection.is_closed:
                publisher_connection.close()
        except Exception as e:
            print(f"[{PEER_NAME}] Error closing publisher: {e}")
        finally:
            publisher_channel = None
            publisher_connection = None
