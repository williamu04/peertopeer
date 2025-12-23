"""
Configuration settings for P2P Messaging application
Centralized environment variables and constants
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ===== PEER CONFIGURATION =====
PEER_NAME = os.getenv('PEER_NAME', 'Peer1')
PEER_ID = os.getenv('PEER_ID', 'peer1')

# ===== FLASK CONFIGURATION =====
SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-here')
FLASK_PORT = int(os.getenv('FLASK_PORT', 5001))
DEBUG = os.getenv('DEBUG', 'False') == 'True'

# ===== DATABASE CONFIGURATION =====
MYSQL_USER = os.getenv('MYSQL_USER', 'p2p_user')
MYSQL_PASS = os.getenv('MYSQL_PASS', 'p2p_password')
MYSQL_HOST = os.getenv('MYSQL_HOST', 'mysql')
MYSQL_PORT = int(os.getenv('MYSQL_PORT', 3306))
MYSQL_DB = os.getenv('MYSQL_DB', 'p2p_messaging')

SQLALCHEMY_DATABASE_URI = f'mysql+pymysql://{MYSQL_USER}:{MYSQL_PASS}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}'
SQLALCHEMY_TRACK_MODIFICATIONS = False
SQLALCHEMY_ENGINE_OPTIONS = {
    'pool_size': 10,
    'pool_recycle': 3600,
    'pool_pre_ping': True,
}

# ===== RABBITMQ CONFIGURATION =====
RABBITMQ_HOST = os.getenv('RABBITMQ_HOST', 'rabbitmq')
RABBITMQ_PORT = int(os.getenv('RABBITMQ_PORT', 5672))
RABBITMQ_USER = os.getenv('RABBITMQ_USER', 'admin')
RABBITMQ_PASS = os.getenv('RABBITMQ_PASS', 'admin123')
RABBITMQ_EXCHANGE = 'p2p_messages'
RABBITMQ_EXCHANGE_TYPE = 'fanout'
RABBITMQ_HEARTBEAT = 60

# ===== ENCRYPTION CONFIGURATION =====
ENCRYPTION_KEY = os.getenv('ENCRYPTION_KEY', 'p2p_messaging_default_secret_key_2025')

# ===== SOCKETIO CONFIGURATION =====
SOCKETIO_PING_TIMEOUT = 10
SOCKETIO_PING_INTERVAL = 5
SOCKETIO_CORS_ALLOWED_ORIGINS = "*"

# ===== CONNECTION RETRY CONFIGURATION =====
MAX_DB_RETRIES = 10
DB_RETRY_DELAY = 3
MAX_RABBITMQ_RETRIES = 10
RABBITMQ_RETRY_DELAY = 2

# ===== MESSAGE CONFIGURATION =====
DEFAULT_MESSAGE_LIMIT = 100
DEFAULT_MESSAGE_OFFSET = 0

# ===== RabbitMQ Publisher Configuration =====
RABBITMQ_ = 600
RABBITMQ_BLOCKED_TIMEOUT = 30

# ===== Logging Configuration =====
LOG_FORMAT = '[%(name)s] %(levelname)s: %(message)s'
LOG_LEVEL = 'INFO'
