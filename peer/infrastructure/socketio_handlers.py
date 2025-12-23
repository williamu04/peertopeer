"""
SocketIO Event Handlers Module
Handles WebSocket events for real-time communication
"""
from datetime import datetime
from flask_socketio import emit
from config.settings import PEER_NAME, PEER_ID, DEFAULT_MESSAGE_LIMIT, DEFAULT_MESSAGE_OFFSET
from core.crypto import CryptographyManager
from database.operations import add_message, get_all_messages, add_message_log, get_message_stats
from infrastructure.rabbitmq_publisher import publish_with_retry


def register_socketio_handlers(socketio, crypto_manager: CryptographyManager):
    """
    Register all SocketIO event handlers.
    
    Args:
        socketio: Flask-SocketIO instance
        crypto_manager: CryptographyManager instance
    """

    # Track connected clients
    connected_clients = {}

    @socketio.on('connect')
    def handle_connect(auth):
        """Handle client connection"""
        from flask import request
        
        print(f"[{PEER_NAME}] Client connected: {request.sid}")
        connected_clients[request.sid] = {
            'connected_at': datetime.now().isoformat(),
            'peer_id': auth.get('peer_id') if auth else None
        }

        emit('connection_status', {
            'status': 'online',
            'peer_id': PEER_ID,
            'peer_name': PEER_NAME,
            'message': f'Connected to {PEER_NAME}'
        })

    @socketio.on('disconnect')
    def handle_disconnect():
        """Handle client disconnection"""
        from flask import request
        
        print(f"[{PEER_NAME}] Client disconnected: {request.sid}")
        if request.sid in connected_clients:
            del connected_clients[request.sid]

    @socketio.on('load_messages')
    def handle_load_messages(data):
        """Load historical messages"""
        try:
            limit = data.get('limit', DEFAULT_MESSAGE_LIMIT) if data else DEFAULT_MESSAGE_LIMIT
            offset = data.get('offset', DEFAULT_MESSAGE_OFFSET) if data else DEFAULT_MESSAGE_OFFSET

            db_messages = get_all_messages(limit=limit, offset=offset)
            messages_list = [msg.to_dict() for msg in db_messages]

            emit('messages_loaded', {
                'messages': messages_list,
                'count': len(messages_list),
                'peer_name': PEER_NAME
            })
        except Exception as e:
            print(f"[{PEER_NAME}] Error loading messages: {e}")
            emit('error', {'message': str(e)})

    @socketio.on('send_message')
    def handle_send_message(data):
        """Send encrypted message via WebSocket"""
        try:
            text = data.get('text', '').strip() if data else ''

            if not text:
                emit('error', {'message': 'Message cannot be empty'})
                return

            # Prepare message data
            message_data = {
                'sender_id': PEER_ID,
                'sender_name': PEER_NAME,
                'text': text,
                'timestamp': datetime.now().isoformat(),
                'encrypted': True
            }

            # Encrypt message
            try:
                encrypted_payload = crypto_manager.encrypt_message(message_data)
            except Exception as encrypt_err:
                print(f"[{PEER_NAME}] Failed to encrypt message: {encrypt_err}")
                add_message_log(PEER_ID, 'encrypt', 'failure', details=str(encrypt_err))
                emit('error', {'message': f'Encryption failed: {str(encrypt_err)}'})
                return

            # Message will be stored when received from RabbitMQ consumer
            
            # Publish to RabbitMQ
            success = publish_with_retry(
                'p2p_messages',
                encrypted_payload.encode('utf-8'),
                retries=3,
                delay=0.5
            )

            if not success:
                print(f"[{PEER_NAME}] Failed to publish to RabbitMQ after retries")
                add_message_log(PEER_ID, 'send', 'failure', details='RabbitMQ publish failed after retries')
                emit('error', {'message': 'RabbitMQ publish failed'})
                return

            # Log success
            add_message_log(PEER_ID, 'send', 'success')
            print(f"[{PEER_NAME}] Sent encrypted message: {text[:50]}...")

            # Emit success response
            emit('message_sent', {
                'success': True,
                'timestamp': message_data['timestamp']
            })

            # Broadcast to all clients
            socketio.emit('new_message', {
                'sender_id': message_data['sender_id'],
                'sender_name': message_data['sender_name'],
                'text': message_data['text'],
                'timestamp': message_data['timestamp'],
                'encrypted': True
            })

        except Exception as e:
            print(f"[{PEER_NAME}] Error sending message: {e}")
            emit('error', {'message': str(e)})

    @socketio.on('get_status')
    def handle_get_status():
        """Get peer status"""
        try:
            stats = get_message_stats(PEER_ID)

            emit('status_update', {
                'peer_id': PEER_ID,
                'peer_name': PEER_NAME,
                'status': 'online',
                'message_count': stats.get('total_messages', 0),
                'database_message_count': stats.get('total_messages', 0),
                'encryption_enabled': True,
                'encryption_method': 'AES-128-CBC (Fernet)',
                'key_derivation': 'PBKDF2-HMAC-SHA256',
                'connected_clients': len(connected_clients)
            })
        except Exception as e:
            emit('error', {'message': str(e)})

    return connected_clients
