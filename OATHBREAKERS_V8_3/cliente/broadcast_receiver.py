import threading
import json
import os
import time

class BroadcastListener(threading.Thread):
    def __init__(self, udp_sock, callback):
        super().__init__(daemon=True)
        self.udp_sock = udp_sock
        self.callback = callback

    def run(self):
        while True:
            try:
                data, _ = self.udp_sock.recvfrom(65536)
                obj = json.loads(data.decode())
                self.callback(obj)
            except Exception:
                break
