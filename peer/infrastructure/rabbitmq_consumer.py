"""
RabbitMQ Consumer Module
Handles message consumption from RabbitMQ
"""
import pika
import time
from threading import Thread
from config.settings import (
    PEER_NAME, PEER_ID, RABBITMQ_HOST, RABBITMQ_PORT, RABBITMQ_USER, RABBITMQ_PASS,
    RABBITMQ_EXCHANGE, RABBITMQ_EXCHANGE_TYPE, RABBITMQ_HEARTBEAT, RABBITMQ_BLOCKED_TIMEOUT,
    MAX_RABBITMQ_RETRIES, RABBITMQ_RETRY_DELAY
)
from core.crypto import CryptographyManager
from database.operations import add_message, add_message_log, add_connection_log
from infrastructure.rabbitmq_publisher import create_publisher_connection, publisher_lock

# Global consumer connection
connection = None
consumer_channel = None


def connect_to_rabbitmq(app):
    """
    Establish connection to RabbitMQ.
    
    Returns:
        bool: True if connection successful, False otherwise
    """
    global connection, consumer_channel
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

            connection = pika.BlockingConnection(parameters)
            consumer_channel = connection.channel()
            consumer_channel.exchange_declare(
                exchange=RABBITMQ_EXCHANGE,
                exchange_type=RABBITMQ_EXCHANGE_TYPE,
                durable=True
            )

            result = consumer_channel.queue_declare(queue=f'{PEER_ID}_queue', durable=True)
            queue_name = result.method.queue

            consumer_channel.queue_bind(exchange=RABBITMQ_EXCHANGE, queue=queue_name)

            print(f"[{PEER_NAME}] Connected to RabbitMQ successfully")
            add_connection_log(PEER_ID, PEER_NAME, 'connect', 'online')

            return True

        except Exception as e:
            print(f"[{PEER_NAME}] Failed to connect to RabbitMQ: {e}")
            connection = None
            consumer_channel = None
            return False


def consume_messages(crypto_manager: CryptographyManager, socketio, app):
    """
    Consume and decrypt messages from RabbitMQ, store in MySQL.
    
    Args:
        crypto_manager: CryptographyManager instance for decryption
        socketio: Flask-SocketIO instance for emitting to clients
    """
    global consumer_channel
    with app.app_context():
        try:
            def callback(ch, method, properties, body):
                try:
                    # Decrypt message
                    try:
                        encrypted_payload = body.decode('utf-8')
                        message_data = crypto_manager.decrypt_message(encrypted_payload)
                    except Exception as decrypt_err:
                        print(f"[{PEER_NAME}] Failed to decrypt message: {decrypt_err}")
                        add_message_log(PEER_ID, 'decrypt', 'failure', details=str(decrypt_err))
                        ch.basic_nack(delivery_tag=method.delivery_tag)
                        return

                    # Only store messages from OTHER peers
                    if message_data['sender_id'] != PEER_ID:
                        try:
                            db_message = add_message(
                                sender_id=message_data['sender_id'],
                                sender_name=message_data['sender_name'],
                                text=message_data['text'],
                                encrypted=True
                            )

                            if db_message:
                                add_message_log(PEER_ID, 'receive', 'success', db_message.id)
                                print(f"[{PEER_NAME}] Received & stored: {message_data['text'][:50]}... from {message_data['sender_name']}")

                                # Emit to connected clients
                                socketio.emit('new_message', {
                                    'sender_id': message_data['sender_id'],
                                    'sender_name': message_data['sender_name'],
                                    'text': message_data['text'],
                                    'timestamp': message_data['timestamp'],
                                    'encrypted': True
                                })
                            else:
                                print(f"[{PEER_NAME}] Failed to store message in database")
                                add_message_log(PEER_ID, 'receive', 'failure', details='Database storage failed')

                        except Exception as db_err:
                            print(f"[{PEER_NAME}] Database error: {db_err}")
                            add_message_log(PEER_ID, 'receive', 'failure', details=str(db_err))

                    ch.basic_ack(delivery_tag=method.delivery_tag)

                except Exception as e:
                    print(f"[{PEER_NAME}] Error processing message: {e}")
                    ch.basic_nack(delivery_tag=method.delivery_tag)

            consumer_channel.basic_qos(prefetch_count=1)
            consumer_channel.basic_consume(queue=f'{PEER_ID}_queue', on_message_callback=callback)

            print(f"[{PEER_NAME}] Waiting for encrypted messages...")
            consumer_channel.start_consuming()

        except Exception as e:
            print(f"[{PEER_NAME}] Error consuming messages: {e}")
            consumer_channel = None


def start_consumer_thread(crypto_manager: CryptographyManager, socketio, app):
    """
    Start message consumer in background thread and reconnect if it fails.
    
    Args:
        crypto_manager: CryptographyManager instance
        socketio: Flask-SocketIO instance
    """

    def run_consumer():
        while True:
            try:
                if not connect_to_rabbitmq(app):
                    time.sleep(RABBITMQ_RETRY_DELAY)
                    continue

                # Ensure publisher is ready
                with publisher_lock:
                    if not create_publisher_connection(app):
                        pass  # Will retry on next iteration

                consume_messages(crypto_manager, socketio, app)

            except Exception as e:
                print(f"[{PEER_NAME}] Consumer crashed: {e}")
                time.sleep(RABBITMQ_RETRY_DELAY)

    consumer_thread = Thread(target=run_consumer, daemon=True)
    consumer_thread.start()
