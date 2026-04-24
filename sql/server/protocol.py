"""
Протокол MyDB

Запрос:
    [4 bytes] magic: 0xDEADBEEF
    [4 bytes] path_length
    [4 bytes] body_length
    [N bytes] path
    [M bytes] body

Ответ:
    [4 bytes] magic: 0xDEADBEEF
    [4 bytes] status_code
    [4 bytes] body_length
    [N bytes] body (JSON)
"""

import struct
import json

MAGIC = 0xDEADBEEF

# HTTP статусы
STATUS_OK           = 200
STATUS_CREATED      = 201
STATUS_BAD_REQUEST  = 400
STATUS_NOT_FOUND    = 404
STATUS_CONFLICT     = 409
STATUS_SERVER_ERROR = 500


def encode_request(path: str, body: str) -> bytes:
    path_bytes = path.encode('utf-8')
    body_bytes = body.encode('utf-8')

    header = struct.pack('>III', MAGIC, len(path_bytes), len(body_bytes))
    return header + path_bytes + body_bytes


def decode_request(data: bytes) -> tuple[str, str]:
    magic, path_len, body_len = struct.unpack('>III', data[:12])

    if magic != MAGIC:
        raise ValueError(f"Invalid magic number: {magic:#010x}")

    path = data[12 : 12 + path_len].decode('utf-8')
    body = data[12 + path_len : 12 + path_len + body_len].decode('utf-8')

    return path, body


def encode_response(status: int, body: dict | str) -> bytes:
    if isinstance(body, dict):
        body_str = json.dumps(body, ensure_ascii=False, indent=2)
    else:
        body_str = body

    body_bytes = body_str.encode('utf-8')
    header = struct.pack('>III', MAGIC, status, len(body_bytes))
    return header + body_bytes


def decode_response(data: bytes) -> tuple[int, dict]:
    magic, status, body_len = struct.unpack('>III', data[:12])

    if magic != MAGIC:
        raise ValueError(f"Invalid magic number: {magic:#010x}")

    body_str = data[12 : 12 + body_len].decode('utf-8')
    body = json.loads(body_str)

    return status, body


def recv_all(sock, length: int) -> bytes:
    data = b''
    while len(data) < length:
        chunk = sock.recv(length - len(data))
        if not chunk:
            raise ConnectionError("Connection closed")
        data += chunk
    return data