"""
Database Operations Layer
CRUD operations and database queries without business logic
"""
from database.models import db, Message, MessageLog, ConnectionLog


def init_db(app):
    """
    Initialize database with Flask app.
    Creates tables if they don't exist.
    
    Args:
        app: Flask application instance
    """
    with app.app_context():
        db.create_all()
        print("[Database] Tables created/verified")


def add_message(sender_id: str, sender_name: str, text: str, encrypted: bool = True, recipient_id: str = None):
    """
    Add a new message to database.
    
    Args:
        sender_id: Unique peer identifier
        sender_name: Peer display name
        text: Message content
        encrypted: Whether message is encrypted
        recipient_id: Optional specific recipient (None for broadcast)
    
    Returns:
        Message: Created message object, or None if failed
    """
    try:
        message = Message(
            sender_id=sender_id,
            sender_name=sender_name,
            text=text,
            encrypted=encrypted,
            recipient_id=recipient_id
        )
        db.session.add(message)
        db.session.commit()
        return message
    except Exception as e:
        db.session.rollback()
        print(f"[Database Error] Failed to add message: {e}")
        return None


def get_all_messages(limit: int = 100, offset: int = 0):
    """
    Get all messages from database with pagination.
    
    Args:
        limit: Number of messages to return
        offset: Number of messages to skip
    
    Returns:
        List[Message]: Messages sorted by timestamp (descending)
    """
    try:
        messages = Message.query.order_by(Message.created_at.desc()).limit(limit).offset(offset).all()
        return messages
    except Exception as e:
        print(f"[Database Error] Failed to get messages: {e}")
        return []


def add_message_log(peer_id: str, operation: str, status: str = 'success', message_id: int = None, details: str = None):
    """
    Add operation log entry.
    
    Args:
        peer_id: Peer identifier
        operation: Operation type ('send', 'receive', 'encrypt', 'decrypt')
        status: Operation status ('success', 'failure', 'pending')
        message_id: Associated message ID (optional)
        details: Additional details (usually error messages)
    """
    try:
        log = MessageLog(
            message_id=message_id,
            peer_id=peer_id,
            operation=operation,
            status=status,
            details=details
        )
        db.session.add(log)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"[Database Error] Failed to add message log: {e}")


def add_connection_log(peer_id: str, peer_name: str, event_type: str, status: str = 'online', 
                       ip_address: str = None, message_count: int = 0):
    """
    Add connection log entry.
    
    Args:
        peer_id: Peer identifier
        peer_name: Peer display name
        event_type: 'connect', 'disconnect', 'heartbeat'
        status: 'online', 'offline', 'reconnecting'
        ip_address: Peer IP address
        message_count: Number of messages
    """
    try:
        log = ConnectionLog(
            peer_id=peer_id,
            peer_name=peer_name,
            event_type=event_type,
            status=status,
            ip_address=ip_address,
            message_count=message_count
        )
        db.session.add(log)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"[Database Error] Failed to add connection log: {e}")


def get_message_stats(peer_id: str = None):
    """
    Get message statistics.
    
    Args:
        peer_id: Optional filter by peer
    
    Returns:
        dict: Statistics containing total and encrypted message counts
    """
    try:
        query = Message.query
        if peer_id:
            query = query.filter_by(sender_id=peer_id)
        
        total_messages = query.count()
        encrypted_count = query.filter_by(encrypted=True).count()
        
        return {
            'total_messages': total_messages,
            'encrypted_messages': encrypted_count,
            'peer_id': peer_id or 'all'
        }
    except Exception as e:
        print(f"[Database Error] Failed to get statistics: {e}")
        return {}
