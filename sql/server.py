import socket
import threading
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from vdb import VDB


class SimpleDBServer:
    def __init__(self, host='0.0.0.0', port=8888):
        self.host = host
        self.port = port
        self.vdb = VDB()

    def handle_client(self, client_socket, client_address):
        print(f"New connection {client_address[0]}:{client_address[1]}")

        try:
            while True:
                query = ""
                while True:
                    chunk = client_socket.recv(1).decode('utf-8')
                    if not chunk:
                        print(f"Client {client_address[0]}:{client_address[1]} disconnected")
                        return

                    if chunk == '\n':
                        break

                    query += chunk

                query = query.strip()
                if not query:
                    continue

                print(f"Запрос от {client_address[0]}: {query}")

                try:
                    result = self.vdb.execute(query)
                    response = f"SUCCESS: {result}\n"
                except Exception as e:
                    response = f"ERROR: {str(e)}\n"

                client_socket.send(response.encode('utf-8'))
                print(f"Send ans_query to {client_address[0]}")

        except Exception as e:
            print(f"ERROR while working with {client_address[0]}: {e}")
        finally:
            client_socket.close()
            print(f"Connection with {client_address[0]}:{client_address[1]} is closed")

    def start(self):
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        try:
            server_socket.bind((self.host, self.port))
            server_socket.listen(10)

            print("-" * 12)
            print(f"VeloDB Server is runned")
            print(f"Address {self.host}:{self.port}")
            print(f"How to connect:  telnet localhost {self.port}")
            print("-" * 12)
            #CREATE DATABASE test
            #SET DATABASE test;
            #CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT);
            #INSERT INTO users VALUES (1, 'John');
            #SELECT * FROM users;

            while True:
                client_socket, client_address = server_socket.accept()

                client_thread = threading.Thread(
                    target=self.handle_client,
                    args=(client_socket, client_address),
                    daemon=True
                )
                client_thread.start()

        except KeyboardInterrupt:
            print("\nServer stopped by user")
        except Exception as e:
            print(f"ERROR {e}")
        finally:
            server_socket.close()
            print("Server is closed")


if __name__ == '__main__':
    server = SimpleDBServer(host='0.0.0.0', port=8888)
    server.start()