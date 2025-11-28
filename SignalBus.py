from PyQt6 import QtCore


class EventBus(QtCore.QObject):
    cfg_changed = QtCore.pyqtSignal(bool,str,str)
    tcpnotice = QtCore.pyqtSignal(str)
    dataReceived = QtCore.pyqtSignal(bytes)
    frame_parsed = QtCore.pyqtSignal(dict)
    tcp_set = QtCore.pyqtSignal(dict)
    tcpwarningOccured = QtCore.pyqtSignal(str)
    tcperrorOccured = QtCore.pyqtSignal(str)
    thread_ended = QtCore.pyqtSignal()
    tcpstart_requested = QtCore.pyqtSignal()
    tcpstop_requested = QtCore.pyqtSignal()
    server_ready = QtCore.pyqtSignal()
    finished = QtCore.pyqtSignal()
bus = EventBus()