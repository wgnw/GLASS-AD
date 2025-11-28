from PyQt6 import QtCore
import os,struct,threading,json
from datetime import datetime
from SignalBus import bus

class FrameSaver(QtCore.QObject):
    # region fmt
    FMT_MONO8 = 1  # 8-bit gray
    FMT_MONO16 = 2  # 16-bit gray
    FMT_RGB24 = 3  # 8-bit x3
    FMT_RGBA32 = 4  # 8-bit x4
    byte_per_pixel = {
        FMT_MONO8: 1,
        FMT_MONO16: 2,
        FMT_RGB24: 3,
        FMT_RGBA32: 4,
    }
    # 헤더 포맷: [length:4][format:2][width:4][height:4][endian:1]  (빅엔디안)
    #             >I          H          I           I          B
    HEADER_STRUCT = struct.Struct(">IHIIB")
    HEADER_SIZE = HEADER_STRUCT.size  # 4+2+4+4+1 = 15 bytes
    # endregion
    def __init__(self,out_dir: str, parent=None):
        super().__init__(parent)
        self.out_dir = out_dir
        self._lock = threading.Lock()
        self._last_sec = ""
        self._seq = 0
        os.makedirs(self.out_dir, exist_ok=True)
        bus.dataReceived.connect(self.bytes_to_raw, QtCore.Qt.ConnectionType.QueuedConnection)
        bus.frame_parsed.connect(self.save_frame, QtCore.Qt.ConnectionType.QueuedConnection)

    def bytes_to_raw(self,data_bytes:bytes):
        length, fmt, width, height, endian_flag = self.HEADER_STRUCT.unpack_from(data_bytes, 0)
        if length <= 0:
            bus.tcperrorOccured.emit("데이터 바이트 길이가 맞지않습니다.")
            return False
        if fmt not in self.byte_per_pixel:
            bus.tcperrorOccured.emit("지원되지 않는 포맷입니다")
            return False
        if width <= 0 or height <= 0:
            bus.tcperrorOccured.emit("이미지 사이즈가 맞지않습니다.")
            return False
        payload = data_bytes[self.HEADER_SIZE:self.HEADER_SIZE + length]
        expected = width*height*self.byte_per_pixel[fmt]
        if length != expected:
            bus.tcperrorOccured.emit("헤더정보에러")
            return False
        parsed_data = {
            "length": length,
            "format": fmt,
            "width": width,
            "height": height,
            "endian": endian_flag,
            "payload": payload
        }
        bus.frame_parsed.emit(parsed_data)
        return True
    def _load_time(self):
        now = datetime.now()
        day = now.strftime("%Y%m%d")
        sec = now.strftime("_%H_%M_%S")   # 초까지
        with self._lock:
            if self._last_sec != sec:
                self._last_sec = sec
                self._seq = 0
            else:
                self._seq += 1
            seq = self._seq
        sec_name = f"{sec}_{seq:04d}"
        return day,sec_name
    def save_frame(self, parsed_frame:dict):
        # 파일 경로 만들고 즉시 기록
        day_name,sec_name = self._load_time()
        if day_name is None or sec_name is None:
            bus.tcperrorOccured.emit("파일이름 생성 실패")
            return False
        header_json = {
            "length": parsed_frame["length"],
            "format": parsed_frame["format"],
            "width": parsed_frame["width"],
            "height": parsed_frame["height"],
            "endian": parsed_frame["endian"]
        }
        os.makedirs(f"{self.out_dir}/{day_name}", exist_ok=True)
        try:
            with open(f"{self.out_dir}/{day_name}/{sec_name}.json","w",encoding="utf-8") as f:
                json.dump(header_json,f,ensure_ascii=False,indent=4)
        except FileNotFoundError as fe:
            bus.tcperrorOccured.emit("파일이 이미 존재하거나 생성할수없습니다.")
            print(fe)
            return False
        except Exception as e:
            bus.tcperrorOccured.emit("파일 저장 예외")
            print(e)
            return False

        try:
            with open(f"{self.out_dir}/{day_name}/{sec_name}.raw", "wb") as f:
                f.write(parsed_frame["payload"])
        except FileNotFoundError as fe:
            bus.tcperrorOccured.emit("파일이 이미 존재하거나 생성할수없습니다.")
            print(fe)
            return False
        except Exception as e:
            bus.tcpwarningOccured.emit("데이터 저장 실패")
            print(e)
            return False
        return True