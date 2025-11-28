from __future__ import annotations
import sys,json
import TCP_conn_GUI as Tcui
from PyQt6 import QtWidgets as Qt
from PyQt6 import QtGui
from datetime import datetime
from SignalBus import bus
import ServerControl

class MainWindow(Qt.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ADProject")
        self.central = Qt.QWidget(self)
        self.setCentralWidget(self.central)
        self.hbox = Qt.QHBoxLayout(self.central)
        self.setMinimumSize(1000,700)
        self._build_tcp_ui()
        self._build_system_view_ui()
        self._build_btn_ui()
        self._build_menu_bar()
        self.tcui = None
        self.adjustSize()
        self.__load_ip_port()
        # region wiring
        bus.cfg_changed.connect(self.__load_ip_port)
        bus.tcpnotice.connect(self._print_notice_log)
        bus.tcpwarningOccured.connect(self._print_warning_log)
        bus.tcperrorOccured.connect(self._print_error_log)
        bus.finished.connect(self._enable_start_btn)
        # endregion
        # region status
        # endregion

    def _append_colored(self, text: str, color: str):
        cursor = self.conn_txt_logs.textCursor()
        cursor.movePosition(QtGui.QTextCursor.MoveOperation.End)  # 커서 맨끝
        fmt = QtGui.QTextCharFormat()
        fmt.setForeground(QtGui.QBrush(QtGui.QColor(color)))
        cursor.setCharFormat(fmt)
        cursor.insertText(text + "\n")  # 색상 유지한 채 삽입
        self.conn_txt_logs.setTextCursor(cursor)
        self.conn_txt_logs.ensureCursorVisible()
    def _print_notice_log(self,logs):
        now = datetime.now()
        sec = now.strftime("[%H:%M:%S]")
        self._append_colored(f"{sec}:{logs}","#9aa0a6")
    def _print_warning_log(self,logs):
        now = datetime.now()
        sec = now.strftime("[%H:%M:%S]")
        self._append_colored(f"{sec}:{logs}","#e69f00")
    def _print_error_log(self,logs):
        now = datetime.now()
        sec = now.strftime("[%H:%M:%S]")
        self._append_colored(f"{sec}:{logs}","#ff4d4f")
    def mousePressEvent(self, event: QtGui.QMouseEvent):
        # self..setText("")
        pass
    def _build_tcp_ui(self):
        tcp_view = Qt.QWidget()
        t_vbox = Qt.QVBoxLayout(tcp_view)

        tcp_config = Qt.QGroupBox("TCP/UDP 연결")
        tc_vbox = Qt.QVBoxLayout(tcp_config)

        config_container = Qt.QWidget()
        cfg_vbox = Qt.QVBoxLayout(config_container)

        self.label_receiver_type = Qt.QLabel()
        self.label_receiver_type.setText("연결 타입:")
        self.label_receiver_type.setMinimumSize(200, 30)
        cfg_vbox.addWidget(self.label_receiver_type)

        self.label_receiver_ip = Qt.QLabel()
        self.label_receiver_ip.setText("ip주소:")
        self.label_receiver_ip.setMinimumSize(200,30)
        cfg_vbox.addWidget(self.label_receiver_ip)
        self.label_receiver_port = Qt.QLabel()
        self.label_receiver_port.setText("포트:")
        self.label_receiver_port.setMinimumSize(200,30)
        cfg_vbox.addWidget(self.label_receiver_port)
        self.label_saver_outdir = Qt.QLabel()
        self.label_saver_outdir.setText("수신한 파일저장경로:")
        self.label_saver_outdir.setMinimumSize(200, 30)
        cfg_vbox.addWidget(self.label_saver_outdir)
        self.btn_start_connect = Qt.QPushButton("수신 대기 시작")
        self.btn_start_connect.setMinimumSize(200,30)
        self.btn_start_connect.clicked.connect(self._start_tcp_control)
        cfg_vbox.addWidget(self.btn_start_connect)
        btn_stop_connect = Qt.QPushButton("수신 대기 종료")
        btn_stop_connect.setMinimumSize(200, 30)
        btn_stop_connect.clicked.connect(self._stop_tcp_control)
        cfg_vbox.addWidget(btn_stop_connect)

        tc_vbox.addWidget(config_container)
        t_vbox.addWidget(tcp_config,1)

        self.conn_logs_box = Qt.QGroupBox("통신 로그")
        lg_box = Qt.QVBoxLayout(self.conn_logs_box)
        self.conn_txt_logs = Qt.QPlainTextEdit()
        self.conn_txt_logs.setStyleSheet("""
                    QPlainTextEdit {
                        background-color: #000;
                        color: #fff;
                    }
                """)
        self.conn_txt_logs.setReadOnly(True)
        lg_box.addWidget(self.conn_txt_logs)
        t_vbox.addWidget(self.conn_logs_box,2)

        self.hbox.addWidget(tcp_view,1)

    def _build_system_view_ui(self):
        self.system_view = Qt.QWidget()
        v2 = Qt.QVBoxLayout(self.system_view)

        self.status_box = Qt.QGroupBox("시스템 현황")
        st_box = Qt.QVBoxLayout(self.status_box)
        self.tbl_stats = Qt.QTableWidget(0, 2)
        self.tbl_stats.setStyleSheet("""
            QTableWidget {
                background-color: #000;
                color: #fff;
                gridline-color: #555;
                selection-background-color: #333;
                selection-color: #fff;
            }
            QHeaderView::section {
                background-color: #111;
                color: #fff;
            }
            QHeaderView::section {
                background-color: #111;  /* 헤더 배경 */
                color: #fff;
            }
        """)
        self.tbl_stats.resizeColumnsToContents()
        self.tbl_stats.resizeRowsToContents()
        self.tbl_stats.setHorizontalHeaderLabels(["키", "값"])
        st_box.addWidget(self.tbl_stats)
        v2.addWidget(self.status_box,1)

        self.sys_logs_box = Qt.QGroupBox("시스템 로그")
        lg_box = Qt.QVBoxLayout(self.sys_logs_box)
        self.sys_txt_logs = Qt.QPlainTextEdit()
        self.sys_txt_logs.setStyleSheet("""
            QPlainTextEdit {
                background-color: #000;
                color: #fff;
            }
        """)
        self.sys_txt_logs.setReadOnly(True)
        lg_box.addWidget(self.sys_txt_logs)
        v2.addWidget(self.sys_logs_box,2)

        self.hbox.addWidget(self.system_view,1)
    def _build_btn_ui(self):
        self.btn_group = Qt.QWidget()
        btn_vbox = Qt.QVBoxLayout(self.btn_group)

        self.manual_group = Qt.QGroupBox("단일 Infer")
        mg_vbox = Qt.QVBoxLayout(self.manual_group)

        selection_container = Qt.QWidget()
        scon_vbox = Qt.QVBoxLayout(selection_container)
        selection_container.setMaximumSize(400, 100)
        text_img_path = Qt.QLineEdit()
        text_img_path.setPlaceholderText("판단할 이미지의 경로")
        btn_select_img = Qt.QPushButton("이미지 선택")
        scon_vbox.addWidget(text_img_path)
        scon_vbox.addWidget(btn_select_img)

        model_container = Qt.QWidget()
        icon_vbox = Qt.QVBoxLayout(model_container)
        model_container.setMaximumSize(400, 100)
        text_model_path = Qt.QLineEdit()
        text_model_path.setPlaceholderText("판단에 사용할 모델경로")
        btn_select_model = Qt.QPushButton("모델 선택")
        icon_vbox.addWidget(text_model_path)
        icon_vbox.addWidget(btn_select_model)

        btn_infer = Qt.QPushButton("이미지 판단")
        btn_infer.setMaximumSize(80, 30)

        mg_vbox.addWidget(selection_container)
        mg_vbox.addWidget(model_container)
        mg_vbox.addWidget(btn_infer)
        btn_vbox.addWidget(self.manual_group)

        self.auto_group = Qt.QGroupBox("자동 Infer")
        ag_vbox = Qt.QVBoxLayout(self.auto_group)
        imgs_path = Qt.QLineEdit()
        imgs_path.setPlaceholderText("이미지 버퍼 폴더")
        self.btn_select_path = Qt.QPushButton("경로폴더 선택")
        self.btn_infer_auto = Qt.QPushButton("이미지 판단 시작")
        ag_vbox.addWidget(imgs_path)
        ag_vbox.addWidget(self.btn_select_path)
        ag_vbox.addWidget(self.btn_infer_auto)
        btn_vbox.addWidget(self.auto_group)

        self.hbox.addWidget(self.btn_group, 1)
    def _build_menu_bar(self):
        # 상단바 생성 및 설정
        bar = self.menuBar()

        menu_conn = bar.addMenu("연결")

        act_config = QtGui.QAction("연결설정", self)

        act_config.triggered.connect(self.conn_config)

        menu_conn.addActions([act_config])
        return bar
    def _start_tcp_control(self):
        try:
            self.btn_start_connect.setDisabled(True)
            self._print_notice_log("서버실행기 생성시작")
            self.module = ServerControl.ServerControl(self)
            self.module.start_thread()
        except Exception as e:
            self._print_error_log("서버실행기 생성실패")
            self.btn_start_connect.setDisabled(False)
            print(e)
    def _stop_tcp_control(self):
        self.module.stop_server()
    def _enable_start_btn(self):
        self.btn_start_connect.setDisabled(False)
    def conn_config(self):
        if getattr(self, "config_win", None) and self.tcui.isVisible():
            self.tcui.raise_()
            self.tcui.activateWindow()
            return
        self.tcui = Tcui.ConnfigWindow(self)
        self.tcui.show()
    def __load_ip_port(self):
        try:
            with open("config/conn_config.json", "r", encoding="utf-8") as f:
                data = json.load(f)
            if data["type"]:
                self.label_receiver_type.setText("연결 타입: TCP")
            else:
                self.label_receiver_type.setText("연결 타입: UDP")
            self.label_receiver_ip.setText(f"ip주소: {data['host_ip']}")
            self.label_receiver_port.setText(f"포트: {data['port']}")
            self.label_saver_outdir.setText(f"수신한 파일저장경로: {data['out_dir']}")
            self._print_notice_log("설정 불러오기 성공")
        except Exception as e:
            self._print_error_log("설정 불러오기 실패")
def main():
    app = Qt.QApplication(sys.argv)

    win = MainWindow()
    win.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()