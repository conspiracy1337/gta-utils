from PyQt5 import QtCore


class LogRedirector(QtCore.QObject):
    log_signal = QtCore.pyqtSignal(str)

    def __init__(self, original_stream):
        super().__init__()
        self.original_stream = original_stream

    def write(self, text):
        if text.strip():
            self.log_signal.emit(text)
        if self.original_stream is not None:
            self.original_stream.write(text)

    def flush(self):
        if self.original_stream is not None:
            self.original_stream.flush()
