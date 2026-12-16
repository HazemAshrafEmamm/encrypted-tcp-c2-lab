#!/usr/bin/env python3
"""Test the protocol module."""

import socket
import struct
from cryptography.fernet import Fernet
from protocol import SecureChannel

key = b'HFxIlXrVoMOAXduFIcNJPYsyg7DqRexvZnIGPYrqm2E='
channel = SecureChannel(key)

# Test encryption/decryption
test_msg = b"whoami"
encrypted = channel.fernet.encrypt(test_msg)
print(f"Original: {test_msg}")
print(f"Encrypted: {encrypted}")
decrypted = channel.fernet.decrypt(encrypted)
print(f"Decrypted: {decrypted}")

# Test framing
length_prefix = struct.pack('!I', len(encrypted))
print(f"Length prefix: {length_prefix.hex()}")
print(f"Total frame: {len(length_prefix + encrypted)} bytes")

# Test socket communication (if server is running)
try:
    sock = socket.socket()
    sock.settimeout(2)
    sock.connect(('127.0.0.1', 4444))
    channel.send(sock, test_msg)
    response = channel.recv(sock)
    print(f"Response: {response.decode() if response else 'None'}")
    sock.close()
except ConnectionRefusedError:
    print("Server not running")
except Exception as e:
    print(f"Error: {e}")
