"""
Core Cryptography Manager
Handles symmetric encryption/decryption for P2P message communication
"""
import os
import base64
import json
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend


class CryptographyManager:
    """
    Manages symmetric encryption/decryption using Fernet (AES-128-CBC)
    for P2P message communication.
    """

    def __init__(self, shared_secret: str):
        """
        Initialize the cryptography manager with a shared secret.
        
        Args:
            shared_secret (str): Shared password/secret between all peers
        """
        self.shared_secret = shared_secret
        self.cipher = self._derive_cipher()

    def _derive_cipher(self) -> Fernet:
        """
        Derive a Fernet cipher from the shared secret using PBKDF2-HMAC.
        This ensures consistent key derivation across all peers.
        
        Returns:
            Fernet: Fernet cipher object for encryption/decryption
        """
        # Use a fixed salt (in production, consider using environment-specific salt)
        salt = b'p2p_messaging_salt_16bytes!!'[:16]

        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=480000,  # OWASP recommended minimum
            backend=default_backend()
        )

        key = base64.urlsafe_b64encode(kdf.derive(self.shared_secret.encode()))
        return Fernet(key)

    def encrypt_message(self, message: dict) -> str:
        """
        Encrypt a message dictionary to a base64-encoded string.
        
        Args:
            message (dict): Message dictionary to encrypt
        
        Returns:
            str: Base64-encoded encrypted message
        """
        try:
            # Convert dict to JSON string
            json_str = json.dumps(message)
            # Encrypt the JSON string
            encrypted_bytes = self.cipher.encrypt(json_str.encode('utf-8'))
            # Return as base64 string for easy transmission
            return base64.b64encode(encrypted_bytes).decode('utf-8')
        except Exception as e:
            print(f"Encryption error: {e}")
            raise

    def decrypt_message(self, encrypted_message: str) -> dict:
        """
        Decrypt an encrypted message from a base64-encoded string.
        
        Args:
            encrypted_message (str): Base64-encoded encrypted message
        
        Returns:
            dict: Decrypted message dictionary
        """
        try:
            # Decode from base64
            encrypted_bytes = base64.b64decode(encrypted_message.encode('utf-8'))
            # Decrypt the message
            decrypted_bytes = self.cipher.decrypt(encrypted_bytes)
            # Parse JSON back to dictionary
            return json.loads(decrypted_bytes.decode('utf-8'))
        except Exception as e:
            print(f"Decryption error: {e}")
            raise


def get_crypto_manager(shared_secret: str = None) -> CryptographyManager:
    """
    Factory function to get or create a CryptographyManager instance.
    
    Args:
        shared_secret (str, optional): Shared secret for encryption
    
    Returns:
        CryptographyManager: Initialized cryptography manager
    """
    if shared_secret is None:
        shared_secret = os.getenv('ENCRYPTION_KEY', 'p2p_messaging_default_secret_key_2025')
    
    return CryptographyManager(shared_secret)
