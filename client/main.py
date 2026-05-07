import socket
import sys
import os


class SimpleClient:
    def __init__(self, host='127.0.0.1', port=8888):
        self.host = host
        self.port = port
        self.sock = None

    def connect(self) -> bool:
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((self.host, self.port))
            return True
        except ConnectionRefusedError:
            print("Cannot connect to server")
            self.sock = None
            return False
        except Exception as e:
            print(f"ERROR {e}")
            self.sock = None
            return False

    def disconnect(self):
        if self.sock:
            self.sock.close()
            self.sock = None

    def send_query(self, query: str) -> str:
        if not self.sock:
            return "No connection with server"

        try:
            self.sock.send(f"{query}\n".encode('utf-8'))

            response = ""
            while True:
                chunk = self.sock.recv(1).decode('utf-8')
                if not chunk or chunk == '\n':
                    break
                response += chunk

            return response

        except (BrokenPipeError, ConnectionResetError):
            return "Connection was lost"
        except Exception as e:
            return f"ERROR {str(e)}"

    def read_from_keyboard(self) -> str:
        lines = []
        prompt = "velodb> "

        while True:
            try:
                line = input(prompt).strip()
            except (KeyboardInterrupt, EOFError):
                return "\\q;"

            if not line and not lines:
                continue

            lines.append(line)

            if line.endswith(';'):
                break

            prompt = "      > "

        return " ".join(lines).strip()

    def run(self):
        print("-" * 12)
        print("VeloDB Started")
        print(f"{self.host}:{self.port}")
        print("-" * 12)

        if not self.connect():
            return

        print("Connected")
        print("\nEnter commands ending ';'")
        print("'\\q;' to quit")
        print("-" * 12)

        try:
            while True:
                query = self.read_from_keyboard()

                if not query:
                    continue

                if query == "\\q;":
                    print("Session is ended")
                    break

                response = self.send_query(query)

                if response.startswith("SUCCESS:"):
                    result = response[8:].strip()
                    print(f"{result}")
                elif response.startswith("ERROR:"):
                    error = response[6:].strip()
                    print(f"{error}")
                else:
                    print(f"{response}")

                print()

        except (KeyboardInterrupt, EOFError):
            print("Session is ended")
        finally:
            self.disconnect()


if __name__ == '__main__':
    client = SimpleClient()
    client.run()