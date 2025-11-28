#length → 4바이트, fmt → 2바이트, width → 4바이트, height → 4바이트, endian → 1바이트
# 총합 헤더길이 15바이트

from PyQt6 import QtCore
import socket,json,threading
from SignalBus import bus
from typing import Optional

socket_op = Optional[socket.socket]

class TCPServer(QtCore.QObject):
    def __init__(self,parent=None):
        super().__init__(parent)
        # region setting
        self._is_tcp = True
        self._host: str = ""
        self._port: int = 9000
        self._max_payload: int = 40960
        self._sock_timeout: float = 2.0
        self._conn_timeout: float = 2.0
        self._max_conn_queue: int = 1
        # endregion
        # region initial
        self._main_sock: socket_op = None
        self._listen_socket: socket_op = None
        self.stop_request = threading.Event()
        # endregion
        # region buffer
        self._buffer = bytearray()
        self._data_len: int | None = None
        self._max_len: int = 64 * 1024 * 1024
        self._buffer_length: int = 0
        # endregion
        bus.tcpstop_requested.connect(self._stop_requested, QtCore.Qt.ConnectionType.QueuedConnection)

    def operate_client(self):
        if not self.load_conn_cfg():
            bus.finished.emit()
            return False
        if not self.set_listen_socket():
            bus.finished.emit()
            return False
        if not self.wait_client_and_recv():
            bus.finished.emit()
            return False
        bus.finished.emit()
        return True
    def load_conn_cfg(self):
        try:
            with open("config/conn_config.json", "r", encoding="utf-8") as f:
                cfg = json.load(f)
            self._is_tcp = bool(cfg.get("type", True))
            self._host = str(cfg.get("host_ip", ""))
            self._port = int(cfg.get("port", 9000))
            self._max_payload = int(cfg.get("payload", 65536))
            self._sock_timeout = float(cfg.get("sock_timeout", 2.0))
            self._conn_timeout = float(cfg.get("conn_timeout", 1.0))
            bus.tcpnotice.emit("연결 설정 불러오기 성공")
            return True
        except (FileNotFoundError, KeyError, ValueError) as e:
            bus.tcperrorOccured.emit(f"연결 설정 불러오기 실패")
            print(e)
            return False
    def close_main_socket(self):
        if self._main_sock:
            try:
                self._main_sock.close()
                bus.tcpnotice.emit("메인소켓종료됨")
            except SystemError as e:
                bus.tcpwarningOccured.emit("메인소켓종료 실패")
                print(e)
                return False
            self._main_sock = None
            return True
    def close_listen_socket(self):
        if self._listen_socket:
            try:
                self._listen_socket.close()
                bus.tcpnotice.emit("리슨소켓종료됨")
            except SystemError as e:
                bus.tcpwarningOccured.emit("리슨소켓종료 실패")
                print(e)
                return False
            self._listen_socket = None
            return True
    def set_listen_socket(self):
        if not self._host or not self._port:
            bus.tcpwarningOccured.emit("호스트 혹은 포트가 비어있습니다.")
            return False
        if self._is_tcp:
            self.close_main_socket()
            try:
                self._listen_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self._listen_socket.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
                self._listen_socket.bind((self._host,self._port))
                self._listen_socket.listen(self._max_conn_queue)
                self._listen_socket.settimeout(self._conn_timeout)
                bus.tcpnotice.emit(f"TCP 서버 준비완료: {self._host,self._port}")
                return True
            except ConnectionError as e:
                self.close_listen_socket()
                bus.tcperrorOccured.emit("TCP 서버 준비실패")
                print(e)
                return False
        else:
            self.close_listen_socket()
            try:
                self._main_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                self._main_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                self._main_sock.bind((self._host, self._port))
                self._main_sock.settimeout(self._sock_timeout)
                bus.tcpnotice.emit(f"UDP 서버 준비완료: {self._host,self._port}")
                return True
            except ConnectionError as e:
                self.close_main_socket()
                bus.tcperrorOccured.emit("UDP 서버 준비실패")
                print(e)
                return False
    def wait_client_and_recv(self):
        bus.tcpnotice.emit("수신 대기 시작")
        if not self._listen_socket:
            bus.tcpwarningOccured.emit("리슨소켓이 준비되지않았습니다.")
            return False
        while not self.stop_request.is_set():
            bus.tcpnotice.emit("클라이언트 요청 대기 중...")
            try:
                self._main_sock, addr = self._listen_socket.accept()
                bus.tcpnotice.emit(f"클라이언트 연결됨: {addr}")
                self._main_sock.settimeout(self._sock_timeout)
                self._buffer.clear()
                self._data_len = 0
                bus.tcpnotice.emit("데이터 수신 대기중...")
            except socket.timeout as e:
                bus.tcpnotice.emit("리슨소켓 타임아웃")
                print(e)
                continue
            except OSError as oe:
                bus.tcperrorOccured.emit(f"연결/수신 예외: {type(oe).__name__}: {oe}")
            except Exception as se:
                bus.tcperrorOccured.emit(f"연결/수신 예외: {type(se).__name__}: {se}")
                return False
            while not self.stop_request.is_set():
                try:
                    chunk = self._main_sock.recv(self._max_payload)
                    if not chunk:
                        bus.tcpnotice.emit("데이터 수신 종료")
                        self.close_main_socket()
                        break
                    self._buffer.extend(chunk)

                except socket.timeout as e:
                    bus.tcpnotice.emit("데이터수신 타임아웃")
                    print(e)
                except (ConnectionResetError, BrokenPipeError, OSError) as e:
                    bus.tcperrorOccured.emit(f"연결 비정상 종료: {e}")
                    if len(self._buffer) != 0:
                        self._buffer.clear()
                    break
                except Exception as se:
                    bus.tcperrorOccured.emit(f"수신 예외 발생: {type(se).__name__}: {se}")
                    return False
                if self._data_len == 0:
                    if len(self._buffer) < 15:
                        print("헤더정보 부족")
                        continue
                    self._data_len = int.from_bytes(self._buffer[0:4],"big")
                    continue
                if self._data_len > 15 + self._max_len:
                    bus.tcperrorOccured.emit(f"파일 크기 이상: {self._data_len}bytes")
                    break
                if len(self._buffer) - 15 < self._data_len:
                    continue

                frame = bytes(self._buffer[:15+self._data_len])
                bus.tcpnotice.emit(f"데이터 수신함:{self._data_len}bytes")
                bus.dataReceived.emit(frame)
                break
        if not self.close_listen_socket():
            return False
        bus.tcpnotice.emit("수신 대기 종료됨")
        return True
    def _stop_requested(self):
        self.stop_request.set()
if __name__ == "__main__":
    srv = TCPServer()
    srv.operate_client()