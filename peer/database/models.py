"""
SQLAlchemy ORM Models for P2P Messaging
Defines database schema and entities
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class Message(db.Model):
    """
    Message model for storing P2P messages in MySQL database.
    Stores sender info, message content, timestamp, and encryption metadata.
    """
    __tablename__ = 'messages'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    sender_id = db.Column(db.String(50), nullable=False, index=True)
    sender_name = db.Column(db.String(100), nullable=False)
    recipient_id = db.Column(db.String(50), nullable=True, index=True)  # None = broadcast
    text = db.Column(db.Text, nullable=False)
    encrypted = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now, index=True)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.now, onupdate=datetime.now)

    def to_dict(self):
        """Convert message to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'sender_id': self.sender_id,
            'sender_name': self.sender_name,
            'recipient_id': self.recipient_id,
            'text': self.text,
            'encrypted': self.encrypted,
            'timestamp': self.created_at.isoformat(),
            'created_at': self.created_at.isoformat()
        }

    def __repr__(self):
        return f'<Message id={self.id} sender={self.sender_name}>'


class MessageLog(db.Model):
    """
    Audit log model for tracking message operations.
    Stores operation history for debugging and compliance.
    """
    __tablename__ = 'message_logs'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    message_id = db.Column(db.Integer, db.ForeignKey('messages.id'), nullable=True)
    peer_id = db.Column(db.String(50), nullable=False)
    operation = db.Column(db.String(50), nullable=False)  # 'send', 'receive', 'encrypt', 'decrypt'
    status = db.Column(db.String(20), default='success')  # 'success', 'failure', 'pending'
    details = db.Column(db.Text, nullable=True)  # Error details if failed
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now, index=True)

    def to_dict(self):
        return {
            'id': self.id,
            'message_id': self.message_id,
            'peer_id': self.peer_id,
            'operation': self.operation,
            'status': self.status,
            'details': self.details,
            'created_at': self.created_at.isoformat()
        }

    def __repr__(self):
        return f'<MessageLog id={self.id} operation={self.operation}>'


class ConnectionLog(db.Model):
    """
    Connection tracking model for monitoring peer connections.
    Tracks when peers connect, disconnect, and their status.
    """
    __tablename__ = 'connection_logs'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    peer_id = db.Column(db.String(50), nullable=False, index=True)
    peer_name = db.Column(db.String(100), nullable=False)
    event_type = db.Column(db.String(50), nullable=False)  # 'connect', 'disconnect', 'heartbeat'
    status = db.Column(db.String(20), default='online')  # 'online', 'offline', 'reconnecting'
    ip_address = db.Column(db.String(50), nullable=True)
    message_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now, index=True)

    def to_dict(self):
        return {
            'id': self.id,
            'peer_id': self.peer_id,
            'peer_name': self.peer_name,
            'event_type': self.event_type,
            'status': self.status,
            'ip_address': self.ip_address,
            'message_count': self.message_count,
            'created_at': self.created_at.isoformat()
        }

    def __repr__(self):
        return f'<ConnectionLog id={self.id} peer={self.peer_id}>'
