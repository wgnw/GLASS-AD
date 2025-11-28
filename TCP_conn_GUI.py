import json,sys
from PyQt6 import QtWidgets as Qt
import PyQt6.QtGui as Qtg
from SignalBus import bus

class ConnfigWindow(Qt.QMainWindow):
    def __init__(self,parent=None):
        super().__init__(parent)
        self.setWindowTitle("통신 연결 설정")
        self.central = Qt.QWidget(self)
        self.setCentralWidget(self.central)
        self.main_hbox = Qt.QHBoxLayout(self.central)
        self.is_type_tcp = None
        self._build_tcp_cfg()
        self._load_conn_cfg()

        self.adjustSize()

    def mousePressEvent(self, event: Qtg.QMouseEvent):
        self.notice_label.setText("")
    def _build_tcp_cfg(self):
        conn_cfg = Qt.QGroupBox("연결관련 설정")
        cfg_vbox = Qt.QVBoxLayout(conn_cfg)

        radio_group = Qt.QGroupBox("연결 타입")
        radio_group.setMinimumSize(100, 60)
        rd_box = Qt.QHBoxLayout(radio_group)
        self.rb_tcp = Qt.QRadioButton("TCP")
        self.rb_udp = Qt.QRadioButton("UDP")
        self.rb_tcp.setChecked(True)

        mode_group = Qt.QButtonGroup(self)
        mode_group.setExclusive(True)
        mode_group.addButton(self.rb_tcp, 0)  # id=0
        mode_group.addButton(self.rb_udp, 1)
        rd_box.addWidget(self.rb_tcp)
        rd_box.addWidget(self.rb_udp)
        cfg_vbox.addWidget(radio_group)

        ip_label = Qt.QLabel("수신할 ip주소(ipv4)")
        cfg_vbox.addWidget(ip_label)
        self.text_ip = Qt.QLineEdit()
        self.text_ip.setMinimumSize(100, 25)
        self.text_ip.setMaximumSize(300,25)
        cfg_vbox.addWidget(self.text_ip)
        cfg_vbox.addSpacing(20)
        cfg_vbox.addStretch(1)
        port_label = Qt.QLabel("수신할 포트번호(0~65536)")
        cfg_vbox.addWidget(port_label)
        self.text_port = Qt.QLineEdit()
        self.text_port.setMinimumSize(100, 25)
        self.text_port.setMaximumSize(300, 25)
        cfg_vbox.addWidget(self.text_port)
        cfg_vbox.addSpacing(20)
        cfg_vbox.addStretch(1)
        payload_label = Qt.QLabel("패킷당 바이트량(4096~65536KB)")
        cfg_vbox.addWidget(payload_label)
        self.text_payload = Qt.QLineEdit()
        self.text_payload.setMinimumSize(100, 25)
        self.text_payload.setMaximumSize(300, 25)
        cfg_vbox.addWidget(self.text_payload)
        cfg_vbox.addSpacing(20)
        cfg_vbox.addStretch(1)
        _conn_timeout_label = Qt.QLabel("listen소켓 타임아웃 시간(기본값 5초)")
        cfg_vbox.addWidget(_conn_timeout_label)
        self.text_conn_timeout = Qt.QLineEdit()
        self.text_conn_timeout.setMinimumSize(100, 25)
        self.text_conn_timeout.setMaximumSize(300, 25)
        cfg_vbox.addWidget(self.text_conn_timeout)
        cfg_vbox.addSpacing(20)
        cfg_vbox.addStretch(1)
        socket_timeout_label = Qt.QLabel("소켓타임아웃시간(기본값 1초)")
        cfg_vbox.addWidget(socket_timeout_label)
        self.text_socket_timeout = Qt.QLineEdit()
        self.text_socket_timeout.setMinimumSize(100, 25)
        self.text_socket_timeout.setMaximumSize(300, 25)
        cfg_vbox.addWidget(self.text_socket_timeout)
        cfg_vbox.addSpacing(20)
        cfg_vbox.addStretch(1)
        out_dir_label = Qt.QLabel("수신한 파일 저장경로")
        cfg_vbox.addWidget(out_dir_label)
        self.text_out_dir = Qt.QLineEdit()
        self.text_out_dir.setMinimumSize(100, 25)
        self.text_out_dir.setMaximumSize(300, 25)
        cfg_vbox.addWidget(self.text_out_dir)
        cfg_vbox.addSpacing(20)
        cfg_vbox.addStretch(1)
        btn_con = Qt.QWidget()
        btn_hbox = Qt.QHBoxLayout(btn_con)

        btn_set_cfg = Qt.QPushButton("연결설정 적용")
        btn_set_cfg.setMinimumSize(100, 25)
        btn_set_cfg.setMaximumSize(100, 25)
        btn_set_cfg.clicked.connect(self.set_conn_cfg)
        btn_hbox.addWidget(btn_set_cfg)

        self.notice_label = Qt.QLabel("")
        btn_set_cfg.setMinimumSize(100, 25)
        btn_set_cfg.setMaximumSize(100, 25)
        btn_hbox.addWidget(self.notice_label)
        cfg_vbox.addWidget(btn_con)

        self.main_hbox.addWidget(conn_cfg)
    def _load_conn_cfg(self):
        try:
            with open("config/conn_config.json", "r", encoding="utf-8") as f:
                data = json.load(f)
            if data["type"]:
                self.rb_tcp.setChecked(True)
            else:
                self.rb_udp.setChecked(True)
            self.text_ip.setText(data["host_ip"])
            self.text_port.setText(data["port"])
            self.text_payload.setText(data["payload"])
            self.text_socket_timeout.setText(data["sock_timeout"])
            self.text_conn_timeout.setText(data["conn_timeout"])
            self.text_out_dir.setText(data["out_dir"])
            self.notice_label.setText("설정 불러오기 성공")
        except Exception as e:
            self.notice_label.setText("설정 불러오기 실패")
    def set_conn_cfg(self):
        if self.rb_tcp.isChecked():
            self.is_type_tcp = True
        elif self.rb_udp.isChecked():
            self.is_type_tcp = False
        try:
            with open("config/conn_config.json", "r", encoding="utf-8") as f:
                data = json.load(f)
            data["type"] = self.is_type_tcp
            data["host_ip"] = self.text_ip.text()
            data["port"] = self.text_port.text()
            data["payload"] = self.text_payload.text()
            data["sock_timeout"] = self.text_socket_timeout.text()
            data["conn_timeout"] = self.text_conn_timeout.text()
            data["out_dir"] = self.text_out_dir.text()
            try:
                with open("config/conn_config.json", "w", encoding="utf-8") as f:
                    json.dump(data,f,ensure_ascii=False,indent=4)
                bus.cfg_changed.emit(self.is_type_tcp,self.text_ip.text(),self.text_port.text())
                self.notice_label.setText("설정 저장 성공")
            except Exception as e:
                self.notice_label.setText("설정 저장 실패")
        except Exception as e:
            self.notice_label.setText("설정 저장 실패")
def main():
    app = Qt.QApplication(sys.argv)

    win = ConnfigWindow()
    win.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()