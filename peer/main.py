"""
P2P Messaging Application - Main Entry Point
Orchestrates Flask app, SocketIO, and RabbitMQ integration
"""
import time
from flask import Flask, render_template, request
from flask_socketio import SocketIO

# Import configurations
from config.settings import (
    SECRET_KEY, FLASK_PORT, PEER_NAME, PEER_ID,
    SQLALCHEMY_DATABASE_URI, SQLALCHEMY_TRACK_MODIFICATIONS, SQLALCHEMY_ENGINE_OPTIONS,
    ENCRYPTION_KEY, SOCKETIO_PING_TIMEOUT, SOCKETIO_PING_INTERVAL, SOCKETIO_CORS_ALLOWED_ORIGINS,
    MAX_DB_RETRIES, DB_RETRY_DELAY, MAX_RABBITMQ_RETRIES, RABBITMQ_RETRY_DELAY
)

# Import database layer
from database.models import db
from database.operations import init_db

# Import core modules
from core.crypto import get_crypto_manager

# Import infrastructure
from infrastructure.rabbitmq_consumer import start_consumer_thread
from infrastructure.rabbitmq_publisher import create_publisher_connection, close_publisher
from infrastructure.socketio_handlers import register_socketio_handlers

# ===== FLASK AND SOCKETIO INITIALIZATION =====
app = Flask(__name__)
app.config['SECRET_KEY'] = SECRET_KEY
app.config['SQLALCHEMY_DATABASE_URI'] = SQLALCHEMY_DATABASE_URI
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = SQLALCHEMY_TRACK_MODIFICATIONS
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = SQLALCHEMY_ENGINE_OPTIONS

socketio = SocketIO(
    app,
    cors_allowed_origins=SOCKETIO_CORS_ALLOWED_ORIGINS,
    ping_timeout=SOCKETIO_PING_TIMEOUT,
    ping_interval=SOCKETIO_PING_INTERVAL
)

# Initialize database with app
db.init_app(app)

# Initialize crypto manager
crypto_manager = get_crypto_manager(ENCRYPTION_KEY)


# ===== ROUTES =====
@app.route('/')
def index():
    """Serve the main application page"""
    return render_template('index.html', peer_name=PEER_NAME, peer_id=PEER_ID)


# ===== SOCKETIO EVENT REGISTRATION =====
register_socketio_handlers(socketio, crypto_manager)


# ===== APPLICATION STARTUP =====
def initialize_application():
    """
    Initialize database and RabbitMQ connections on startup.
    Includes retry logic for resilience.
    """
    
    # Initialize Database
    print(f"\n{'='*60}")
    print(f"[{PEER_NAME}] Initializing P2P Messaging Application")
    print(f"{'='*60}\n")
    
    db_retry_count = 0
    while db_retry_count < MAX_DB_RETRIES:
        try:
            init_db(app)
            print(f"[{PEER_NAME}] Database initialized successfully\n")
            break
        except Exception as e:
            db_retry_count += 1
            print(f"[{PEER_NAME}] Database connection attempt {db_retry_count}/{MAX_DB_RETRIES} failed: {e}")
            if db_retry_count < MAX_DB_RETRIES:
                time.sleep(DB_RETRY_DELAY)
            else:
                print(f"[{PEER_NAME}] Failed to connect to database after {MAX_DB_RETRIES} attempts")
                raise

    # Initialize RabbitMQ Publisher
    rabbitmq_retry_count = 0
    while rabbitmq_retry_count < MAX_RABBITMQ_RETRIES:
        if create_publisher_connection(app):
            break
        rabbitmq_retry_count += 1
        print(f"[{PEER_NAME}] Retrying RabbitMQ publisher connection ({rabbitmq_retry_count}/{MAX_RABBITMQ_RETRIES})...")
        time.sleep(RABBITMQ_RETRY_DELAY)

    # Start RabbitMQ Consumer Thread
    start_consumer_thread(crypto_manager, socketio, app)
    
    print(f"\n[{PEER_NAME}] Application ready on http://0.0.0.0:{FLASK_PORT}")
    print(f"[{PEER_NAME}] Waiting for connections...\n")


# ===== CLEANUP =====
def shutdown_application():
    """Clean shutdown of resources"""
    print(f"\n[{PEER_NAME}] Shutting down application...")
    close_publisher()
    print(f"[{PEER_NAME}] Application closed gracefully")


# ===== ENTRY POINT =====
if __name__ == '__main__':
    try:
        initialize_application()
        
        # Run SocketIO server
        socketio.run(
            app,
            host='0.0.0.0',
            port=FLASK_PORT,
            debug=False,
            allow_unsafe_werkzeug=True
        )
    except KeyboardInterrupt:
        shutdown_application()
    except Exception as e:
        print(f"[{PEER_NAME}] Application error: {e}")
        shutdown_application()
        raise
