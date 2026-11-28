import base64
import socket


class NtripClient:
    def __init__(self, host, port, mountpoint, user="", password="", timeout=10.0):
        self.host = host
        self.port = int(port)
        self.mountpoint = mountpoint
        self.user = user
        self.password = password
        self.timeout = timeout
        self.sock = None

    def connect(self):
        self.sock = socket.create_connection((self.host, self.port), timeout=self.timeout)
        req = (
            "GET /%s HTTP/1.1\r\n"
            "Host: %s:%d\r\n"
            "Ntrip-Version: Ntrip/2.0\r\n"
            "User-Agent: terminal-tracteur-gps/0.1\r\n"
        ) % (self.mountpoint, self.host, self.port)
        if self.user:
            token = base64.b64encode(("%s:%s" % (self.user, self.password)).encode()).decode()
            req += "Authorization: Basic %s\r\n" % token
        req += "Connection: close\r\n\r\n"
        self.sock.sendall(req.encode())
        header = b""
        while b"\r\n\r\n" not in header:
            chunk = self.sock.recv(1024)
            if not chunk:
                break
            header += chunk
        status = header.split(b"\r\n", 1)[0]
        if b"200" not in status:
            self.close()
            raise ConnectionError("NTRIP: réponse inattendue: %r" % status)
        return status.decode(errors="replace")

    def send_nmea(self, sentence):
        if self.sock is not None:
            self.sock.sendall(sentence.strip().encode() + b"\r\n")

    def read(self, size=4096):
        if self.sock is None:
            return b""
        try:
            return self.sock.recv(size)
        except socket.timeout:
            return b""

    def close(self):
        if self.sock is not None:
            try:
                self.sock.close()
            finally:
                self.sock = None
