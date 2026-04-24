import socket
import struct
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'sql', 'server'))
from protocol import encode_request, decode_response, recv_all


class Client:
    def __init__(self, host='localhost', port=8888):
        self.host = host
        self.port = port
        self.current_db = None

    def connect_and_send(self, query: str) -> tuple[int, dict]:
        path = f"/{self.current_db}" if self.current_db else "/"

        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.connect((self.host, self.port))
                print(f"[+] Connected to {self.host}:{self.port}")

                request_bytes = encode_request(path, query)
                print(f"[*] Sending {len(request_bytes)} bytes...")

                sock.sendall(request_bytes)

                header = recv_all(sock, 12)
                magic, status, body_len = struct.unpack('>III', header)

                body_bytes = recv_all(sock, body_len)
                full_response = header + body_bytes
                status, body = decode_response(full_response)

                return status, body

        except ConnectionRefusedError:
            return None, {"error": "Cannot connect to server. Is it running?"}
        except Exception as e:
            return None, {"error": str(e)}

    def print_response(self, status: int, body: dict):
        if status is None:
            print(f"✗ Error: {body.get('error')}")
            return

        if status == 200 or status == 201:
            print(f"✓ OK (status {status})")
            print(f"Response: {body}")
        else:
            print(f"✗ Error (status {status})")
            print(f"Response: {body}")

    def run(self):
        print("MyDB Client v0.1")
        print("Commands:")
        print("  \\c <db_name>  - connect to database")
        print("  \\q            - quit")
        print("  <SQL>;        - execute query")
        print()

        while True:
            try:
                if self.current_db:
                    prompt = f"mydb ({self.current_db})> "
                else:
                    prompt = "mydb> "

                query = input(prompt).strip()

                if not query:
                    continue

                if query == '\\q':
                    print("Bye!")
                    break

                if query.startswith('\\c '):
                    self.current_db = query[3:].strip()
                    print(f"[*] Switched to database '{self.current_db}'")
                    continue

                status, body = self.connect_and_send(query)
                self.print_response(status, body)

            except KeyboardInterrupt:
                print("\nBye!")
                break
            except EOFError:
                print("\nBye!")
                break


if __name__ == '__main__':
    client = Client(host='localhost', port=8888)
    client.run()