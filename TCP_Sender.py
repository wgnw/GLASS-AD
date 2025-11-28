import struct, socket, json,pathlib, time
FORMAT = {
    "mono8": 1,
    "mono16": 2,
    "rgb24": 3,
    "rgba32": 4,
    "jpeg": 10,
    "png": 11,
}
BYTE_PER_PIXEL = {
    FORMAT["mono8"]: 1,
    FORMAT["mono16"]: 2,
    FORMAT["rgb24"]: 3,
    FORMAT["rgba32"]: 4,
}
HEADER_STRUCT = struct.Struct(">IHIIB")  # length(4), fmt(2), w(4), h(4), endian(1)
HEADER_SIZE = HEADER_STRUCT.size  # 15

class TCPSender:
    def __init__(self):
        self.payload_length = 0
        self.default_fmt = FORMAT["rgb24"]
        self.default_width = 1920
        self.default_height = 1080
        self.default_endian = 1

        self.cfg_path = "sender_cfg.json"
        self.receiver_ip = ""
        self.receiver_port = 0
        self.raw_path = ""
        self.sender_socket = None
        self.simulate_time = 1
    def operate_sending(self):
        self._load_cfg()
        self.start_send()
    def _load_cfg(self):
        try:
            with open(self.cfg_path,"r",encoding="utf-8") as f:
                cfgs = json.load(f)
            self.receiver_ip = cfgs["ip"]
            self.receiver_port = cfgs["port"]
            self.raw_path = cfgs["raw_path"]
            return True
        except Exception as e:
            print(f"파일 열기 실패:{e}")
            return False
    def set_sender_socket(self):
        self.sender_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sender_socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.sender_socket.connect((self.receiver_ip, self.receiver_port))

    def _send_all(self,sock: socket.socket, buf: bytes):
        mv = memoryview(buf)
        total = 0
        while total < len(buf):
            n = sock.send(mv[total:])
            if n <= 0:
                raise ConnectionError("send failed")
            total += n
    def start_send(self):
        folder = pathlib.Path(self.raw_path)
        files = sorted([p for p in folder.iterdir() if p.is_file()])
        try:
            for i, p in enumerate(files):
                self.set_sender_socket()
                with open(p, "rb") as f:
                    payload = f.read()

                if self.default_fmt in BYTE_PER_PIXEL:
                    expected = self.default_width * self.default_height * BYTE_PER_PIXEL[self.default_fmt]
                    if expected != len(payload):
                        print(f"[WARN] size mismatch: expected {expected}, got {len(payload)} for {p.name}")

                header = HEADER_STRUCT.pack(len(payload), self.default_fmt, self.default_width,self.default_height, self.default_endian)
                self._send_all(self.sender_socket, header)
                self._send_all(self.sender_socket, payload)

                print(f"[{i + 1}/{len(files)}] sent {p.name} (fmt={self.default_fmt}, {self.default_width}x{self.default_height}, len={len(payload)})")
                self.sender_socket.close()
                time.sleep(self.simulate_time)
        except Exception as e:
            print(e)
if __name__ == "__main__":
    sender = TCPSender()
    sender.operate_sending()