# socket_server.py
import socket, os, datetime

HOST = "127.0.0.1"
PORT = 8088
SAVE_DIR = "request"
os.makedirs(SAVE_DIR, exist_ok=True)

def recv_until_double_crlf(conn):
    data = b""
    while b"\r\n\r\n" not in data:
        chunk = conn.recv(4096)
        if not chunk: break
        data += chunk
    return data

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((HOST, PORT))
    s.listen(5)
    print(f"[LISTEN] {HOST}:{PORT}")
    while True:
        conn, addr = s.accept()
        with conn:
            print(f"[CONN] {addr}")
            req = recv_until_double_crlf(conn)
            ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
            path = os.path.join(SAVE_DIR, f"{ts}.txt")
            with open(path, "wb") as f: f.write(req)
            print(f"[SAVED] {path}\n{req.decode(errors='ignore')}")
            # 간단 응답(아무거나 상관없음)
            body = b'{"ok":true}'
            conn.sendall(
                b"HTTP/1.1 200 OK\r\n"
                b"Content-Type: application/json\r\n"
                + f"Content-Length: {len(body)}\r\n\r\n".encode()
                + body
            )
