from tcp_server import TcpServer

if __name__ == '__main__':
    server = TcpServer(host='0.0.0.0', port=8888)
    server.start()