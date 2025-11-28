import TCPServer
import FrameSaver
from PyQt6 import QtCore
from SignalBus import bus
from typing import Optional

server_op = Optional[TCPServer.TCPServer]

class ServerControl(QtCore.QObject):
    def __init__(self,parent=None):
        super().__init__(parent)
        self.saver = FrameSaver.FrameSaver("Received")
        self._thread = QtCore.QThread(self)
        self._thread.setObjectName("TCP_Worker")
        self._server:server_op = None

        self._thread.started.connect(self._set_server, QtCore.Qt.ConnectionType.QueuedConnection)
        bus.finished.connect(self._quit_thread_on_finished, QtCore.Qt.ConnectionType.QueuedConnection)

        bus.server_ready.connect(self._start_server,QtCore.Qt.ConnectionType.QueuedConnection)
    def _set_server(self):
        try:
            self._server = TCPServer.TCPServer()
            self._server.moveToThread(self._thread)
            bus.tcpstart_requested.connect(self._server.operate_client, QtCore.Qt.ConnectionType.QueuedConnection)
            self._server.destroyed.connect(lambda: setattr(self,"_server", None))
            bus.server_ready.emit()
            bus.tcpnotice.emit("서버 생성됨")
            return True
        except Exception as e:
            bus.tcperrorOccured.emit("서버생성실패")
            print(e)
            return False
    def start_thread(self):
        if not self._thread.isRunning() and self._server is None:
            try:
                self._thread.start()
            except Exception as e:
                bus.tcperrorOccured.emit("스레드 실행 실패")
                print(e)
        else:
            bus.tcpwarningOccured.emit("서버스레드가 이미 실행중입니다.")
    def _start_server(self):
        bus.tcpnotice.emit("서버실행요청 보냄")
        bus.tcpstart_requested.emit()
    def stop_server(self):
        bus.tcpnotice.emit("서버중단요청 보냄")
        bus.tcpstop_requested.emit()
    def _quit_thread_on_finished(self):
        if self._server is not None:
            self._server.deleteLater()
            self._server = None
        try:
            self._thread.quit()
            self._thread.wait()
            bus.tcpnotice.emit("스레드 종료됨")
            bus.thread_ended.emit()
        except Exception as e:
            bus.tcperrorOccured.emit("스레드종료 에러")
            print(e)
