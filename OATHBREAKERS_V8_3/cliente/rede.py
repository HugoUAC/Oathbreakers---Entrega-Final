import socket
import json

from cliente import PORT, INT_SIZE, WAIT_OP, ATTACK_OP

class NetworkClient:
    def __init__(self, ip, tcp_port=PORT):
        self.conn = socket.socket()
        self.conn.connect((ip, tcp_port))

        self.udp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.udp_sock.bind(('', 0))

        self.udp_port = self.udp_sock.getsockname()[1]

        self._send_int(self.conn, self.udp_port, INT_SIZE)

    def _send_int(self, s, v, n):
        s.send(v.to_bytes(n, "big", signed=True))

    def _recv_int(self, s, n):
        data = s.recv(n)
        return int.from_bytes(data, "big", signed=True)
    
    def receive_int(self,connection, n_bytes: int) -> int:
        data = connection.recv(n_bytes)
        return int.from_bytes(data, byteorder='big', signed=True)

    def _send_str(self, s, v):
        s.sendall(v.encode())

    def _recv_str(self, s, n):
        return s.recv(n).decode()

    def _send_obj(self, s, o):
        d = json.dumps(o).encode()
        self._send_int(s, len(d), INT_SIZE)
        s.send(d)

    def _recv_obj(self, s):
        n = self._recv_int(s, INT_SIZE)
        return json.loads(s.recv(n).decode())

    def send_name(self, name):
        padded = name[:10].ljust(10)
        self._send_str(self.conn, padded)

    def recv_classes(self):
        return self._recv_obj(self.conn)

    def send_class(self, cls):
        self._send_obj(self.conn, cls)

    def recv_signal(self):
        return self._recv_str(self.conn, INT_SIZE)

    def recv_int(self):
        return self._recv_int(self.conn, INT_SIZE)

    def send_cmd(self, cmd):
        self._send_str(self.conn, cmd)

    def send_wait(self):
        self._send_str(self.conn, WAIT_OP)

    def send_attack(self):
        self._send_str(self.conn, ATTACK_OP)

    def close(self):
        self.conn.close()
        self.udp_sock.close()