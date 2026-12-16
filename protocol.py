#!/usr/bin/env python3
"""
Shared protocol module for encrypted, length-preframed TCP communication.
Used by both Reverse TCP and Bind TCP C2 components.

Protocol Specification:
- Encryption: Fernet (AES-128 in CBC mode with HMAC-SHA256)
- Framing: 4-byte big-endian length prefix (struct.pack('!I', len))
- Message format: [4-byte length][encrypted payload]
"""

import struct
from cryptography.fernet import Fernet
from typing import Tuple, Optional


class ProtocolError(Exception):
    """Custom exception for protocol errors."""
    pass


class SecureChannel:
    """
    Handles encrypted, length-prefixed message framing over a TCP socket.
    """
    
    def __init__(self, key: bytes):
        """
        Initialize with a pre-shared Fernet key.
        
        Args:
            key: 32-byte URL-safe base64-encoded key for Fernet
        """
        self.fernet = Fernet(key)
    
    @staticmethod
    def generate_key() -> bytes:
        """Generate a new Fernet key."""
        return Fernet.generate_key()
    
    def send(self, sock, data: bytes) -> None:
        """
        Encrypt data, prefix with length, and send over socket.
        
        Args:
            sock: Connected socket object
            data: Plaintext bytes to send
        """
        encrypted = self.fernet.encrypt(data)
        length_prefix = struct.pack('!I', len(encrypted))
        sock.sendall(length_prefix + encrypted)
    
    def recv(self, sock) -> Optional[bytes]:
        """
        Receive length-prefixed message, decrypt, and return plaintext.
        
        Args:
            sock: Connected socket object
            
        Returns:
            Decrypted plaintext bytes, or None if connection closed
            
        Raises:
            ProtocolError: If framing is invalid or decryption fails
        """
        # Read 4-byte length prefix
        length_bytes = self._recv_exact(sock, 4)
        if length_bytes is None:
            return None
        
        try:
            msg_len = struct.unpack('!I', length_bytes)[0]
        except struct.error as e:
            raise ProtocolError(f"Invalid length prefix: {e}")
        
        # Sanity check on message length (prevent memory exhaustion)
        if msg_len > 10_000_000:  # 10 MB max
            raise ProtocolError(f"Message too large: {msg_len} bytes")
        
        # Read encrypted payload
        encrypted = self._recv_exact(sock, msg_len)
        if encrypted is None:
            return None
        
        # Decrypt
        try:
            return self.fernet.decrypt(encrypted)
        except Exception as e:
            raise ProtocolError(f"Decryption failed: {e}")
    
    def _recv_exact(self, sock, n: int) -> Optional[bytes]:
        """Receive exactly n bytes from socket."""
        data = b''
        while len(data) < n:
            chunk = sock.recv(n - len(data))
            if not chunk:
                return None if not data else data
            data += chunk
        return data


def create_shared_key() -> bytes:
    """Utility to generate and display a shared key for deployment."""
    key = SecureChannel.generate_key()
    print(f"Shared key (save this!): {key.decode()}")
    return key