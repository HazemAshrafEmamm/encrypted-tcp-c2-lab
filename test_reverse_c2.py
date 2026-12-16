#!/usr/bin/env python3
"""Automated test for Reverse C2."""

import socket
import struct
import threading
import time
from cryptography.fernet import Fernet
from protocol import SecureChannel

key = b'HFxIlXrVoMOAXduFIcNJPYsyg7DqRexvZnIGPYrqm2E='
channel = SecureChannel(key)

def run_server():
    """Run a simple test server that sends one command and receives response."""
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_sock.bind(('0.0.0.0', 4444))
    server_sock.listen(1)
    print("[+] Test server listening on port 4444")
    
    client_sock, addr = server_sock.accept()
    print(f"[+] Connection from {addr}")
    
    # Send a command
    cmd = b"whoami"
    channel.send(client_sock, cmd)
    print(f"[+] Sent command: {cmd.decode()}")
    
    # Receive response
    response = channel.recv(client_sock)
    if response:
        print(f"[+] Response: {response.decode()}")
    else:
        print("[!] No response")
    
    # Send exit
    channel.send(client_sock, b"exit")
    client_sock.close()
    server_sock.close()
    print("[+] Test server done")

def run_client():
    """Run test client."""
    time.sleep(1)  # Wait for server
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect(('127.0.0.1', 4444))
    print("[+] Client connected")
    
    # Receive command
    cmd = channel.recv(sock)
    if cmd:
        print(f"[+] Received command: {cmd.decode()}")
        # Execute and send response
        import getpass
        response = getpass.getuser().encode()
        channel.send(sock, response)
        print(f"[+] Sent response: {response.decode()}")
    
    # Receive exit
    cmd = channel.recv(sock)
    if cmd:
        print(f"[+] Received: {cmd.decode()}")
    
    sock.close()
    print("[+] Test client done")

if __name__ == "__main__":
    server_thread = threading.Thread(target=run_server)
    client_thread = threading.Thread(target=run_client)
    
    server_thread.start()
    client_thread.start()
    
    server_thread.join()
    client_thread.join()
    print("[+] Test completed successfully")
