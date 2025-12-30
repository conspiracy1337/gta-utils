import html
from PyQt5 import QtWidgets, QtGui, QtCore

class LogWidget(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        self.clear_button = QtWidgets.QPushButton("Clear Logs")
        self.clear_button.setStyleSheet("""
            QPushButton {
                background-color: rgb(36, 36, 36);
                color: rgb(255, 255, 255);
                border: none;
                padding: 8px;
                font-family: Consolas;
                font-size: 10pt;
            }
            QPushButton:hover {
                background-color: rgb(50, 50, 50);
            }
        """)

        self.log_view = QtWidgets.QTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setStyleSheet("""
            QTextEdit {
                background-color: rgb(0, 0, 0);
                color: rgb(255, 255, 255);
                font-family: Consolas;
                font-size: 10pt;
                border: none;
            }
        """)

        self.line_count = 0
        self.max_lines = 1000

        layout = QtWidgets.QVBoxLayout()
        layout.addWidget(self.clear_button)
        layout.addWidget(self.log_view)
        layout.setContentsMargins(10, 10, 10, 10)
        self.setLayout(layout)

        self.clear_button.clicked.connect(self._clear_logs)

    def append_log(self, text):
        text_upper = text.upper()
        if any(kw in text_upper for kw in ["ERROR", "FAILED", "EXCEPTION", "TRACEBACK"]):
            color = "#ff4444"  

        elif any(kw in text_upper for kw in ["WARNING", "WARN"]):
            color = "#ffaa00"  

        elif "DEBUG" in text_upper:
            color = "#888888"  

        else:
            color = "#ffffff"  

        escaped_text = html.escape(text.rstrip())
        formatted = f'<span style="color: {color};">{escaped_text}</span><br>'

        self.log_view.moveCursor(QtGui.QTextCursor.End)
        self.log_view.insertHtml(formatted)

        self.line_count += 1
        if self.line_count > self.max_lines:

            cursor = self.log_view.textCursor()
            cursor.movePosition(QtGui.QTextCursor.Start)
            for _ in range(100):
                cursor.select(QtGui.QTextCursor.LineUnderCursor)
                cursor.removeSelectedText()
                cursor.deleteChar()  

            self.line_count -= 100

        scrollbar = self.log_view.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def _clear_logs(self):
        self.log_view.clear()
        self.line_count = 0