import socket
import threading
import struct
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from protocol import decode_request, encode_response, recv_all


def _handle_client(sock, addr):
    with sock:
        try:
            header = recv_all(sock, 12)
            magic, path_len, body_len = struct.unpack('>III', header)

            rest = recv_all(sock, path_len + body_len)
            path, query = decode_request(header + rest)

            print(f"[{addr[0]}] {query[:50]}")

            response = encode_response(200, {
                "status": "ok",
                "received_query": query
            })
            sock.sendall(response)

        except Exception as e:
            print(f"[{addr[0]}] Error: {e}")


class TcpServer:
    def __init__(self, host='0.0.0.0', port=8888):
        self.host = host
        self.port = port

    def start(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_sock:
            server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server_sock.bind((self.host, self.port))
            server_sock.listen(10)

            print(f"[*] Server on {self.host}:{self.port}")

            while True:
                client_sock, addr = server_sock.accept()
                thread = threading.Thread(
                    target=_handle_client,
                    args=(client_sock, addr),
                    daemon=True
                )
                thread.start()
