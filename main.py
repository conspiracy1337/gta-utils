from PyQt5 import QtCore, QtGui, QtWidgets
import sys
import os
import threading

from settings_manager import SettingsManager
from key_simulator import KeySimulator
from macro_executor import MacroExecutor
from hotkey_manager import HotkeyManager
from ui_controller import UIController
from process_utils import ProcessUtils
from crosshair import CrosshairCustomizer
from updater import check_for_updates_silent
from constants import FIELD_STYLESHEET
from log_redirector import LogRedirector
from log_widget import LogWidget

print("Starting GTA Utils...")

features_process = None

_script_lock = threading.Lock()
_script_running = True

def is_script_running():
    with _script_lock:
        return _script_running

def set_script_running(value):
    global _script_running
    with _script_lock:
        _script_running = value

class FocusableLineEdit(QtWidgets.QLineEdit):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._custom_focus_in_handler = None
        self._custom_focus_out_handler = None
        self._ui = None  

        self._associated_label = None  

        self._is_hovered = False

        self.setReadOnly(True)

    def set_ui_reference(self, ui):
        self._ui = ui

        if not hasattr(ui, '_rainbow_fields'):
            ui._rainbow_fields = []
        ui._rainbow_fields.append(self)

    def set_associated_label(self, label):
        self._associated_label = label

    def set_custom_focus_in_handler(self, handler):
        self._custom_focus_in_handler = handler

    def set_custom_focus_out_handler(self, handler):
        self._custom_focus_out_handler = handler

    def enterEvent(self, event):
        self._is_hovered = True
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._is_hovered = False
        if not self.hasFocus():
            self.setStyleSheet("""
                QLineEdit {
                    color: #ffffff;
                    background-color: transparent;
                    border: none;
                    padding: 2px;
                }
                QToolTip {
                    color: black;
                    background-color: white;
                    border: 1px solid black;
                }
            """)
        super().leaveEvent(event)

    def focusInEvent(self, event):
        if self._associated_label:
            from PyQt5.QtGui import QFont
            font = self._associated_label.font()
            font.setBold(True)
            self._associated_label.setFont(font)

        if self._custom_focus_in_handler:
            self._custom_focus_in_handler(event)
        else:
            super().focusInEvent(event)

    def focusOutEvent(self, event):
        if not self._is_hovered:
            self.setStyleSheet("""
                QLineEdit {
                    color: #ffffff;
                    background-color: transparent;
                    border: none;
                    padding: 2px;
                }
                QToolTip {
                    color: black;
                    background-color: white;
                    border: 1px solid black;
                }
            """)

        if self._associated_label:
            from PyQt5.QtGui import QFont
            font = self._associated_label.font()
            font.setBold(False)
            self._associated_label.setFont(font)
            self._associated_label.setStyleSheet("color: #ffffff;")

        if self._custom_focus_out_handler:
            self._custom_focus_out_handler(event)
        else:
            super().focusOutEvent(event)

class Ui_GUI(object):
    def setupUi(self, GUI):

        ProcessUtils.cleanup_firewall_rules()

        GUI.setObjectName("GUI")
        GUI.setFixedSize(800, 620)
        GUI.setStyleSheet("color: rgb(255, 255, 255);\n"
                          "background-color: rgb(0, 0, 0);")

        self.MainWidget = QtWidgets.QWidget(GUI)
        self.MainWidget.setObjectName("MainWidget")
        self.gridLayoutWidget = QtWidgets.QWidget(self.MainWidget)
        self.gridLayoutWidget.setGeometry(QtCore.QRect(10, 10, 780, 100))
        self.gridLayoutWidget.setObjectName("gridLayoutWidget")
        self.HeadlineLayout = QtWidgets.QGridLayout(self.gridLayoutWidget)
        self.HeadlineLayout.setContentsMargins(0, 0, 0, 0)
        self.HeadlineLayout.setObjectName("HeadlineLayout")
        self.GithubBox = QtWidgets.QGroupBox(self.gridLayoutWidget)
        font = QtGui.QFont()
        font.setFamily("Consolas")
        self.GithubBox.setFont(font)
        self.GithubBox.setAlignment(QtCore.Qt.AlignCenter)
        self.GithubBox.setObjectName("GithubBox")
        self.headline = QtWidgets.QLabel(self.GithubBox)
        self.headline.setGeometry(QtCore.QRect(10, 12, 760, 80))
        font = QtGui.QFont()
        font.setFamily("Consolas")
        font.setPointSize(50)
        self.headline.setFont(font)
        self.headline.setStyleSheet("background-color: rgba(255, 255, 255, 0);")
        self.headline.setAlignment(QtCore.Qt.AlignCenter)
        self.headline.setObjectName("headline")
        self.HeadlineLayout.addWidget(self.GithubBox, 0, 0, 1, 1)
        self.TabWidget = QtWidgets.QTabWidget(self.MainWidget)
        self.TabWidget.setGeometry(QtCore.QRect(10, 130, 780, 460))
        font = QtGui.QFont()
        font.setFamily("Consolas")
        self.TabWidget.setFont(font)
        self.TabWidget.setMouseTracking(True)
        self.TabWidget.setFocusPolicy(QtCore.Qt.StrongFocus)
        self.TabWidget.setAcceptDrops(False)
        self.TabWidget.setStyleSheet("color: rgb(0, 0, 0);\n"
                                     "")
        self.TabWidget.setTabShape(QtWidgets.QTabWidget.Rounded)
        self.TabWidget.setObjectName("TabWidget")
        self.tab_1 = QtWidgets.QWidget()
        self.tab_1.setObjectName("tab_1")
        self.select_unarmed_label = QtWidgets.QGroupBox(self.tab_1)
        self.select_unarmed_label.setGeometry(QtCore.QRect(20, 20, 350, 80))
        self.select_unarmed_label.setStyleSheet("color: rgb(255, 255, 255);")
        self.select_unarmed_label.setObjectName("select_unarmed_label")
        self.select_unarmed_key = FocusableLineEdit(self.select_unarmed_label)
        self.select_unarmed_key.setGeometry(QtCore.QRect(0, 10, 350, 60))
        font = QtGui.QFont()
        font.setPointSize(20)
        self.select_unarmed_key.setFont(font)
        self.select_unarmed_key.setCursor(QtGui.QCursor(QtCore.Qt.ArrowCursor))
        self.select_unarmed_key.setAcceptDrops(False)
        self.select_unarmed_key.setStyleSheet(FIELD_STYLESHEET)
        self.select_unarmed_key.setAlignment(QtCore.Qt.AlignCenter)
        self.select_unarmed_key.setObjectName("select_unarmed_key")
        self.phone_label = QtWidgets.QGroupBox(self.tab_1)
        self.phone_label.setGeometry(QtCore.QRect(400, 20, 350, 80))
        self.phone_label.setStyleSheet("color: rgb(255, 255, 255);")
        self.phone_label.setObjectName("phone_label")
        self.phone_key = FocusableLineEdit(self.phone_label)
        self.phone_key.setGeometry(QtCore.QRect(0, 10, 350, 60))
        font = QtGui.QFont()
        font.setPointSize(20)
        self.phone_key.setFont(font)
        self.phone_key.setCursor(QtGui.QCursor(QtCore.Qt.ArrowCursor))
        self.phone_key.setAcceptDrops(False)
        self.phone_key.setStyleSheet(FIELD_STYLESHEET)
        self.phone_key.setAlignment(QtCore.Qt.AlignCenter)
        self.phone_key.setObjectName("phone_key")
        self.lester_up_count_label = QtWidgets.QGroupBox(self.tab_1)
        self.lester_up_count_label.setGeometry(QtCore.QRect(20, 160, 350, 80))
        self.lester_up_count_label.setStyleSheet("color: rgb(255, 255, 255);")
        self.lester_up_count_label.setObjectName("lester_up_count_label")
        self.lester_up_count_value = FocusableLineEdit(self.lester_up_count_label)
        self.lester_up_count_value.setGeometry(QtCore.QRect(0, 10, 350, 60))
        font = QtGui.QFont()
        font.setPointSize(20)
        self.lester_up_count_value.setFont(font)
        self.lester_up_count_value.setCursor(QtGui.QCursor(QtCore.Qt.ArrowCursor))
        self.lester_up_count_value.setAcceptDrops(False)
        self.lester_up_count_value.setStyleSheet(FIELD_STYLESHEET)
        self.lester_up_count_value.setAlignment(QtCore.Qt.AlignCenter)
        self.lester_up_count_value.setObjectName("lester_up_count_value")
        self.mors_up_count_label = QtWidgets.QGroupBox(self.tab_1)
        self.mors_up_count_label.setGeometry(QtCore.QRect(400, 160, 350, 80))
        self.mors_up_count_label.setStyleSheet("color: rgb(255, 255, 255);")
        self.mors_up_count_label.setObjectName("mors_up_count_label")
        self.mors_up_count_value = FocusableLineEdit(self.mors_up_count_label)
        self.mors_up_count_value.setGeometry(QtCore.QRect(0, 10, 350, 60))
        font = QtGui.QFont()
        font.setPointSize(20)
        self.mors_up_count_value.setFont(font)
        self.mors_up_count_value.setCursor(QtGui.QCursor(QtCore.Qt.ArrowCursor))
        self.mors_up_count_value.setAcceptDrops(False)
        self.mors_up_count_value.setStyleSheet(FIELD_STYLESHEET)
        self.mors_up_count_value.setAlignment(QtCore.Qt.AlignCenter)
        self.mors_up_count_value.setObjectName("mors_up_count_value")
        self.mechanic_up_count_label = QtWidgets.QGroupBox(self.tab_1)
        self.mechanic_up_count_label.setGeometry(QtCore.QRect(20, 300, 350, 80))
        self.mechanic_up_count_label.setStyleSheet("color: rgb(255, 255, 255);")
        self.mechanic_up_count_label.setObjectName("mechanic_up_count_label")
        self.mechanic_up_count_value = FocusableLineEdit(self.mechanic_up_count_label)
        self.mechanic_up_count_value.setGeometry(QtCore.QRect(0, 10, 350, 60))
        font = QtGui.QFont()
        font.setPointSize(20)
        self.mechanic_up_count_value.setFont(font)
        self.mechanic_up_count_value.setCursor(QtGui.QCursor(QtCore.Qt.ArrowCursor))
        self.mechanic_up_count_value.setAcceptDrops(False)
        self.mechanic_up_count_value.setStyleSheet(FIELD_STYLESHEET)
        self.mechanic_up_count_value.setAlignment(QtCore.Qt.AlignCenter)
        self.mechanic_up_count_value.setObjectName("mechanic_up_count_value")
        self.status_button = QtWidgets.QPushButton(self.tab_1)
        self.status_button.setGeometry(QtCore.QRect(585, 308, 165, 70))
        self.status_button.setMinimumSize(QtCore.QSize(0, 55))
        font = QtGui.QFont()
        font.setPointSize(15)
        self.status_button.setFont(font)
        self.status_button.setStyleSheet("color: rgb(255, 255, 255);\n"
                                        "background-color: rgb(41, 131, 62);")
        self.status_button.setObjectName("status_button")
        self.settings_button = QtWidgets.QPushButton(self.tab_1)
        self.settings_button.setGeometry(QtCore.QRect(400, 308, 165, 70))
        self.settings_button.setMinimumSize(QtCore.QSize(0, 55))
        font = QtGui.QFont()
        font.setPointSize(15)
        self.settings_button.setFont(font)
        self.settings_button.setStyleSheet("color: rgb(255, 255, 255);\n"
                                          "background-color: rgb(36, 36, 36);")
        self.settings_button.setObjectName("settings_button")
        self.tab_2 = QtWidgets.QWidget()
        self.tab_2.setObjectName("tab_2")
        self.solo_public_session_button = QtWidgets.QPushButton(self.tab_2)
        self.solo_public_session_button.setGeometry(QtCore.QRect(20, 20, 350, 60))
        font = QtGui.QFont()
        font.setPointSize(14)
        self.solo_public_session_button.setFont(font)
        self.solo_public_session_button.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
        self.solo_public_session_button.setStyleSheet("QPushButton { background-color: rgb(50, 50, 50); color: rgb(255, 255, 255); border: 2px solid rgb(100, 100, 100); } QPushButton:hover { background-color: rgb(70, 70, 70); } QToolTip { color: black; background-color: white; border: 1px solid black; }")
        self.solo_public_session_button.setObjectName("solo_public_session_button")
        self.kick_to_singleplayer_button = QtWidgets.QPushButton(self.tab_2)
        self.kick_to_singleplayer_button.setGeometry(QtCore.QRect(20, 100, 350, 60))
        font = QtGui.QFont()
        font.setPointSize(14)
        self.kick_to_singleplayer_button.setFont(font)
        self.kick_to_singleplayer_button.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
        self.kick_to_singleplayer_button.setStyleSheet("QPushButton { background-color: rgb(50, 50, 50); color: rgb(255, 255, 255); border: 2px solid rgb(100, 100, 100); } QPushButton:hover { background-color: rgb(70, 70, 70); } QToolTip { color: black; background-color: white; border: 1px solid black; }")
        self.kick_to_singleplayer_button.setObjectName("kick_to_singleplayer_button")
        self.kill_gta_process_button = QtWidgets.QPushButton(self.tab_2)
        self.kill_gta_process_button.setGeometry(QtCore.QRect(20, 180, 350, 60))
        font = QtGui.QFont()
        font.setPointSize(14)
        self.kill_gta_process_button.setFont(font)
        self.kill_gta_process_button.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
        self.kill_gta_process_button.setStyleSheet("QPushButton { background-color: rgb(50, 50, 50); color: rgb(255, 255, 255); border: 2px solid rgb(100, 100, 100); } QPushButton:hover { background-color: rgb(70, 70, 70); } QToolTip { color: black; background-color: white; border: 1px solid black; }")
        self.kill_gta_process_button.setObjectName("kill_gta_process_button")
        self.tab_6 = QtWidgets.QWidget()
        self.tab_6.setObjectName("tab_6")
        self.toggle_crosshair_label = QtWidgets.QGroupBox(self.tab_6)
        self.toggle_crosshair_label.setGeometry(QtCore.QRect(20, 20, 350, 80))
        self.toggle_crosshair_label.setStyleSheet("color: rgb(255, 255, 255);")
        self.toggle_crosshair_label.setObjectName("toggle_crosshair_label")
        self.toggle_crosshair_key = FocusableLineEdit(self.toggle_crosshair_label)
        self.toggle_crosshair_key.setGeometry(QtCore.QRect(0, 10, 350, 60))
        font = QtGui.QFont()
        font.setPointSize(20)
        self.toggle_crosshair_key.setFont(font)
        self.toggle_crosshair_key.setCursor(QtGui.QCursor(QtCore.Qt.ArrowCursor))
        self.toggle_crosshair_key.setAcceptDrops(False)
        self.toggle_crosshair_key.setStyleSheet(FIELD_STYLESHEET)
        self.toggle_crosshair_key.setAlignment(QtCore.Qt.AlignCenter)
        self.toggle_crosshair_key.setObjectName("toggle_crosshair_key")
        self.horizontalLayoutWidget_2 = QtWidgets.QWidget(self.tab_6)
        self.horizontalLayoutWidget_2.setGeometry(QtCore.QRect(20, 160, 350, 80))
        self.horizontalLayoutWidget_2.setObjectName("horizontalLayoutWidget_2")
        self.PositionLayout = QtWidgets.QHBoxLayout(self.horizontalLayoutWidget_2)
        self.PositionLayout.setContentsMargins(0, 0, 0, 0)
        self.PositionLayout.setSpacing(20)
        self.PositionLayout.setObjectName("PositionLayout")
        self.windowed_button = QtWidgets.QPushButton(self.horizontalLayoutWidget_2)
        self.windowed_button.setMinimumSize(QtCore.QSize(0, 55))
        font = QtGui.QFont()
        font.setPointSize(15)
        self.windowed_button.setFont(font)
        self.windowed_button.setStyleSheet("""
        QToolTip {
        background-color: white;
        color: black;
        border: none;
        }

        QPushButton {
        color: rgb(255, 255, 255);
        background-color: rgb(36, 36, 36);
        border: none;
        }
        """)
        self.windowed_button.setObjectName("windowed_button")
        self.PositionLayout.addWidget(self.windowed_button)
        self.borderless_button = QtWidgets.QPushButton(self.horizontalLayoutWidget_2)
        self.borderless_button.setMinimumSize(QtCore.QSize(0, 55))
        font = QtGui.QFont()
        font.setPointSize(15)
        self.borderless_button.setFont(font)
        self.borderless_button.setStyleSheet("""
        QToolTip {
        background-color: white;
        color: black;
        border: none;
        }

        QPushButton {
        color: rgb(255, 255, 255);
        background-color: rgb(36, 36, 36);
        border: none;
        }
        """)
        self.borderless_button.setObjectName("borderless_button")
        self.PositionLayout.addWidget(self.borderless_button)
        self.horizontalLayoutWidget_3 = QtWidgets.QWidget(self.tab_6)
        self.horizontalLayoutWidget_3.setGeometry(QtCore.QRect(400, 20, 350, 80))
        self.horizontalLayoutWidget_3.setObjectName("horizontalLayoutWidget_3")
        self.TypeLayout = QtWidgets.QHBoxLayout(self.horizontalLayoutWidget_3)
        self.TypeLayout.setContentsMargins(0, 0, 0, 0)
        self.TypeLayout.setSpacing(20)
        self.TypeLayout.setObjectName("TypeLayout")
        self.dot_button = QtWidgets.QPushButton(self.horizontalLayoutWidget_3)
        self.dot_button.setMinimumSize(QtCore.QSize(0, 55))
        font = QtGui.QFont()
        font.setPointSize(15)
        self.dot_button.setFont(font)
        self.dot_button.setStyleSheet("""
        QToolTip {
        background-color: white;
        color: black;
        border: none;
        }

        QPushButton {
        color: rgb(255, 255, 255);
        background-color: rgb(36, 36, 36);
        border: none;
        }
        """)
        self.dot_button.setObjectName("dot_button")
        self.TypeLayout.addWidget(self.dot_button)
        self.custom_button = QtWidgets.QPushButton(self.horizontalLayoutWidget_3)
        self.custom_button.setMinimumSize(QtCore.QSize(0, 55))
        font = QtGui.QFont()
        font.setPointSize(15)
        self.custom_button.setFont(font)
        self.custom_button.setStyleSheet("""
        QToolTip {
        background-color: white;
        color: black;
        border: none;
        }

        QPushButton {
        color: rgb(255, 255, 255);
        background-color: rgb(36, 36, 36);
        border: none;
        }
        """)
        self.custom_button.setObjectName("custom_button")
        self.TypeLayout.addWidget(self.custom_button)
        self.horizontalLayoutWidget_4 = QtWidgets.QWidget(self.tab_6)
        self.horizontalLayoutWidget_4.setGeometry(QtCore.QRect(20, 300, 350, 80))
        self.horizontalLayoutWidget_4.setObjectName("horizontalLayoutWidget_4")
        self.ColorLayout = QtWidgets.QHBoxLayout(self.horizontalLayoutWidget_4)
        self.ColorLayout.setContentsMargins(0, 0, 0, 0)
        self.ColorLayout.setSpacing(20)
        self.ColorLayout.setObjectName("ColorLayout")
        self.offset_button = QtWidgets.QPushButton(self.horizontalLayoutWidget_4)
        self.offset_button.setMinimumSize(QtCore.QSize(0, 55))
        font = QtGui.QFont()
        font.setPointSize(15)
        self.offset_button.setFont(font)
        self.offset_button.setStyleSheet("""
        QToolTip {
        background-color: white;
        color: black;
        border: none;
        }

        QPushButton {
        color: rgb(255, 255, 255);
        background-color: rgb(36, 36, 36);
        border: none;
        }
        """)
        self.offset_button.setObjectName("offset_button")
        self.ColorLayout.addWidget(self.offset_button)
        self.color_button = QtWidgets.QPushButton(self.horizontalLayoutWidget_4)
        self.color_button.setMinimumSize(QtCore.QSize(0, 55))
        font = QtGui.QFont()
        font.setPointSize(15)
        self.color_button.setFont(font)
        self.color_button.setStyleSheet("color: black;")
        self.color_button.setObjectName("color_button")
        self.ColorLayout.addWidget(self.color_button)
        self.PreviewBox = QtWidgets.QGroupBox(self.tab_6)
        self.PreviewBox.setGeometry(QtCore.QRect(400, 160, 350, 220))
        self.PreviewBox.setStyleSheet("color: rgb(255, 255, 255);\n"
                                     "background-color: none;")
        self.PreviewBox.setObjectName("PreviewBox")
        self.gridLayoutWidget_2 = QtWidgets.QWidget(self.PreviewBox)
        self.gridLayoutWidget_2.setGeometry(QtCore.QRect(10, 20, 330, 190))
        self.gridLayoutWidget_2.setObjectName("gridLayoutWidget_2")
        self.PreviewLayout = QtWidgets.QGridLayout(self.gridLayoutWidget_2)
        self.PreviewLayout.setContentsMargins(0, 0, 0, 0)
        self.PreviewLayout.setObjectName("PreviewLayout")
        from PyQt5.QtWidgets import QLabel
        self.crosshair_preview = QLabel(self.gridLayoutWidget_2)
        self.crosshair_preview.setAlignment(QtCore.Qt.AlignCenter)
        self.crosshair_preview.setStyleSheet("background-color: none;")
        self.customizer = CrosshairCustomizer(self.crosshair_preview, self.color_button)
        self.PreviewLayout.addWidget(self.crosshair_preview)

        self.tab_7 = QtWidgets.QWidget()
        self.tab_7.setObjectName("tab_7")

        self.log_widget = LogWidget()

        log_layout = QtWidgets.QVBoxLayout(self.tab_7)
        log_layout.addWidget(self.log_widget)
        log_layout.setContentsMargins(0, 0, 0, 0)

        self.TabWidget.addTab(self.tab_6, "")  

        self.TabWidget.addTab(self.tab_2, "")  

        self.TabWidget.addTab(self.tab_1, "")  

        self.TabWidget.addTab(self.tab_7, "")  

        GUI.setCentralWidget(self.MainWidget)
        self.statusbar = QtWidgets.QStatusBar(GUI)
        self.statusbar.setObjectName("statusbar")
        GUI.setStatusBar(self.statusbar)

        self.retranslateUi(GUI)
        self.TabWidget.setCurrentIndex(0)
        QtCore.QMetaObject.connectSlotsByName(GUI)
        GUI.setTabOrder(self.select_unarmed_key, self.phone_key)
        GUI.setTabOrder(self.phone_key, self.lester_up_count_value)
        GUI.setTabOrder(self.lester_up_count_value, self.mors_up_count_value)
        GUI.setTabOrder(self.mors_up_count_value, self.mechanic_up_count_value)
        GUI.setTabOrder(self.mechanic_up_count_value, self.settings_button)
        GUI.setTabOrder(self.settings_button, self.status_button)
        GUI.setTabOrder(self.toggle_crosshair_key, self.dot_button)
        GUI.setTabOrder(self.dot_button, self.custom_button)
        GUI.setTabOrder(self.custom_button, self.windowed_button)
        GUI.setTabOrder(self.windowed_button, self.borderless_button)
        GUI.setTabOrder(self.borderless_button, self.offset_button)
        GUI.setTabOrder(self.offset_button, self.color_button)
        GUI.setTabOrder(self.color_button, self.TabWidget)
        self.animate_rgb(GUI)

        self.status_button.clicked.connect(self.togglebutton)
        self.settings_button.clicked.connect(self.open_settings)
        self.color_button.clicked.connect(self.customizer.color_button_click)
        self.offset_button.clicked.connect(self.customizer.offset_button_click)
        self.dot_button.clicked.connect(self.customizer.dot_button_click)
        self.custom_button.clicked.connect(self.customizer.custom_button_click)
        self.windowed_button.clicked.connect(self.customizer.windowed_button_click)
        self.borderless_button.clicked.connect(self.customizer.borderless_button_click)

    def _create_macros_tab_editable(self, settings_manager):
        from PyQt5.QtWidgets import (QScrollArea, QWidget, QVBoxLayout, QHBoxLayout,
                                     QGroupBox, QGridLayout, QLabel)
        from PyQt5.QtGui import QFont, QCursor
        from PyQt5.QtCore import Qt

        self.macros_tab = QtWidgets.QWidget()
        self.macros_tab.setObjectName("macros_tab")

        scroll = QScrollArea(self.macros_tab)
        scroll.setWidgetResizable(True)
        scroll.setGeometry(10, 10, 760, 550)
        scroll.setStyleSheet("""
            QScrollArea {
                background-color: rgb(0, 0, 0);
                color: rgb(255, 255, 255);
                border: none;
            }
            QScrollBar:vertical {
                background: #1a1a1a;
                width: 12px;
            }
            QScrollBar::handle:vertical {
                min-height: 20px;
                border-radius: 6px;
            }
        """)
        scroll.setFrameShape(QScrollArea.NoFrame)

        content = QWidget()
        main_layout = QHBoxLayout(content)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(10, 10, 10, 10)

        left_column = QVBoxLayout()
        left_column.setSpacing(15)
        right_column = QVBoxLayout()
        right_column.setSpacing(15)

        self._macros_tab_fields = {}
        self._macros_tab_groups = []  

        self._macros_tab_scroll = scroll  

        macro_tooltips = {
            "ceo_buzzard_key": "Spawns a CEO Buzzard helicopter",
            "spawn_mc_bike_key": "Spawns your MC Bike",
            "request_sparrow_key": "Requests the Sparrow helicopter from your submarine",
            "return_sparrow_key": "Returns the Sparrow back to your submarine",
            "call_mechanic_key": "Opens the Mechanic menu to request a vehicle",
            "mors_repair_all_key": "Calls Mors Mutual to repair all destroyed vehicles",
            "drop_bst_key": "Drops BST (Bull Shark Testosterone) for damage boost",
            "ghost_organization_key": "Activates Ghost Organization to hide from radar",
            "lester_off_radar_key": "Calls Lester to go off the radar",
            "ceo_bribe_authorities_key": "Uses CEO ability to bribe authorities",
            "cops_turn_blind_eye_key": "Calls Lester for Cops Turn Blind Eye ability",
            "remove_stars_key": "Calls Lester to remove wanted level",
            "quit_and_rejoin_ceo_key": "Quits and immediately rejoins CEO organization",
            "ceo_outfit_toggle_key": "Toggles CEO outfit enable/disable status",
            "reequip_outfit_key": "Re-equips your current outfit",
            "activate_thermal_key": "Activates thermal vision goggles",
            "vehicle_thermal_key": "Activates vehicle thermal vision",
            "rebuy_ammo_key": "Opens menu to rebuy all ammo",
            "open_snacks_key": "Opens the snacks menu",
            "toggle_crosshair_key": "Toggles the crosshair overlay on/off",
            "toggle_script_key": "Toggles the script on/off and serves as emergency stop",
        }

        left_groups = [
            ("VEHICLES", [
                ("ceo_buzzard_key", "CEO Buzzard"),
                ("spawn_mc_bike_key", "Spawn MC Bike"),
                ("request_sparrow_key", "Request Sparrow"),
                ("return_sparrow_key", "Return Sparrow"),
                ("call_mechanic_key", "Call Mechanic"),
                ("mors_repair_all_key", "Mors Repair All"),
            ]),
            ("ABILITIES", [
                ("drop_bst_key", "Drop BST"),
                ("ghost_organization_key", "Ghost Organization"),
                ("lester_off_radar_key", "Lester Off Radar"),
                ("ceo_bribe_authorities_key", "CEO Bribe Authorities"),
                ("cops_turn_blind_eye_key", "Cops Turn Blind Eye"),
                ("remove_stars_key", "Remove Wanted Level"),
            ]),
        ]

        right_groups = [
            ("MISCELLANEOUS", [
                ("quit_and_rejoin_ceo_key", "Quit and Rejoin CEO"),
                ("ceo_outfit_toggle_key", "CEO Outfit Toggle"),
                ("reequip_outfit_key", "Reequip Outfit"),
                ("activate_thermal_key", "Activate Thermal"),
                ("vehicle_thermal_key", "Vehicle Thermal"),
                ("rebuy_ammo_key", "Rebuy Ammo"),
                ("open_snacks_key", "Open Snacks"),
                ("toggle_crosshair_key", "Toggle Crosshair"),
                ("toggle_script_key", "Toggle Script / Emergency Stop"),
            ]),
            ("CUSTOM", [
                ("custom_macro_1_key", "Custom Macro 1"),
                ("custom_macro_2_key", "Custom Macro 2"),
                ("custom_macro_3_key", "Custom Macro 3"),
            ]),
        ]

        def create_group(group_name, macros):
            group_box = QGroupBox(group_name)
            group_box.setFont(QFont("Consolas", 9, QFont.Bold))
            group_box.setStyleSheet("""
                QGroupBox {
                    border: none;
                    margin-top: 10px;
                    padding: 10px;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    subcontrol-position: top left;
                    padding: 0 5px;
                }
            """)

            grid = QGridLayout()
            grid.setSpacing(5)
            grid.setContentsMargins(5, 5, 5, 5)

            for row, (field_name, display_name) in enumerate(macros):

                tooltip = macro_tooltips.get(field_name, "")

                label = QLabel(display_name + ":")
                label.setFont(QFont("Consolas", 8))
                label.setStyleSheet("color: #ffffff;")
                if tooltip:
                    label.setToolTip(tooltip)

                edit = FocusableLineEdit()
                edit.setObjectName(field_name)
                edit.setFont(QFont("Consolas", 8))
                edit.setFrame(False)
                edit.setCursor(QCursor(Qt.PointingHandCursor))

                edit.setStyleSheet("""
                    QLineEdit {
                        color: #ffffff;
                        background-color: transparent;
                        border: none;
                        padding: 2px;
                    }
                    QToolTip {
                        color: black;
                        background-color: white;
                        border: 1px solid black;
                    }
                """)

                value = settings_manager.get(field_name, "")
                edit.setText(value if value else "Not Set")
                edit.setPlaceholderText("")

                edit.set_ui_reference(self)
                edit.set_associated_label(label)

                grid.addWidget(label, row, 0, alignment=Qt.AlignLeft)
                grid.addWidget(edit, row, 1)

                self._macros_tab_fields[field_name] = edit

                if field_name.startswith('custom_macro_'):
                    if not hasattr(self, '_custom_macro_labels'):
                        self._custom_macro_labels = {}
                    self._custom_macro_labels[field_name] = label

            group_box.setLayout(grid)

            self._macros_tab_groups.append(group_box)

            return group_box

        for group_name, macros in left_groups:
            left_column.addWidget(create_group(group_name, macros))

        left_column.addStretch()

        for group_name, macros in right_groups:
            right_column.addWidget(create_group(group_name, macros))

        right_column.addStretch()

        main_layout.addLayout(left_column)
        main_layout.addLayout(right_column)

        scroll.setWidget(content)

        self.TabWidget.insertTab(0, self.macros_tab, "Macros")

        self._load_custom_macro_names(settings_manager)
    def _load_custom_macro_names(self, settings_manager):
        if hasattr(self, '_custom_macro_labels'):
            for i in range(1, 4):
                slot_name = f"custom_macro_{i}"
                field_name = f"{slot_name}_key"

                macro_data = settings_manager.get(slot_name, {})
                if macro_data and 'name' in macro_data:
                    custom_name = macro_data['name']

                    if field_name in self._custom_macro_labels:
                        label = self._custom_macro_labels[field_name]
                        label.setText(f"{custom_name}:")

    def _create_recorder_tab(self, settings_manager):
        from PyQt5.QtWidgets import (QScrollArea, QWidget, QVBoxLayout, QHBoxLayout,
                                     QLabel, QComboBox, QLineEdit, QGroupBox,
                                     QRadioButton, QPushButton, QFrame)
        from PyQt5.QtGui import QFont
        from PyQt5.QtCore import Qt

        self.settings_manager = settings_manager

        self.recorder_tab = QtWidgets.QWidget()
        self.recorder_tab.setObjectName("recorder_tab")
        self.recorder_tab.setStyleSheet("background-color: rgb(0, 0, 0);")

        slot_label = QLabel("Macro Slot:", self.recorder_tab)
        slot_label.setGeometry(20, 20, 90, 25)
        slot_label.setFont(QFont("Consolas", 8))
        slot_label.setStyleSheet("color: rgb(255, 255, 255);")

        self._recorder_slot_selector = QComboBox(self.recorder_tab)
        self._recorder_slot_selector.setGeometry(120, 20, 120, 25)
        self._recorder_slot_selector.addItems(["Slot 1", "Slot 2", "Slot 3"])
        self._recorder_slot_selector.setStyleSheet("""
            QComboBox {
                background-color: rgb(36, 36, 36);
                color: rgb(255, 255, 255);
                font-family: Consolas;
                font-size: 8pt;
                padding: 3px;
                border: 1px solid rgb(50, 50, 50);
            }
            QComboBox::drop-down { border: none; }
            QComboBox QAbstractItemView {
                background-color: rgb(36, 36, 36);
                color: rgb(255, 255, 255);
                selection-background-color: rgb(60, 60, 60);
            }
        """)
        self._recorder_slot_selector.currentIndexChanged.connect(self._on_slot_changed)

        name_group = QGroupBox("Macro Name", self.recorder_tab)
        name_group.setGeometry(20, 60, 270, 70)
        name_group.setFont(QFont("Consolas", 8, QFont.Bold))
        name_group.setStyleSheet("""
            QGroupBox {
                color: rgb(255, 255, 255);
                border: 1px solid rgb(60, 60, 60);
                border-radius: 5px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 2px 5px;
                background-color: rgb(0, 0, 0);
            }
        """)

        self._recorder_name_field = QLineEdit(name_group)
        self._recorder_name_field.setGeometry(10, 25, 250, 25)
        self._recorder_name_field.setMaxLength(25)
        self._recorder_name_field.setStyleSheet("""
            QLineEdit {
                background-color: rgb(36, 36, 36);
                color: rgb(255, 255, 255);
                font-family: Consolas;
                font-size: 8pt;
                padding: 3px;
                border: 1px solid rgb(50, 50, 50);
            }
        """)
        self._recorder_name_field.textChanged.connect(self._on_name_changed)

        mode_group = QGroupBox("Activation Mode", self.recorder_tab)
        mode_group.setGeometry(20, 145, 270, 100)
        mode_group.setFont(QFont("Consolas", 8, QFont.Bold))
        mode_group.setStyleSheet("""
            QGroupBox {
                color: rgb(255, 255, 255);
                border: 1px solid rgb(60, 60, 60);
                border-radius: 5px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 2px 5px;
                background-color: rgb(0, 0, 0);
            }
        """)

        self._mode_single = QRadioButton("Single Press", mode_group)
        self._mode_single.setGeometry(10, 25, 250, 20)
        self._mode_single.setFont(QFont("Consolas", 8))
        self._mode_single.setStyleSheet("color: rgb(255, 255, 255);")
        self._mode_single.setToolTip("Execute sequence once per key press")
        self._mode_single.toggled.connect(self._on_mode_changed)

        self._mode_hold = QRadioButton("Hold (Loop)", mode_group)
        self._mode_hold.setGeometry(10, 50, 250, 20)
        self._mode_hold.setFont(QFont("Consolas", 8))
        self._mode_hold.setStyleSheet("color: rgb(255, 255, 255);")
        self._mode_hold.setToolTip("Loop sequence continuously while key is held")
        self._mode_hold.toggled.connect(self._on_mode_changed)

        self._mode_toggle = QRadioButton("Toggle (Press to start/stop)", mode_group)
        self._mode_toggle.setGeometry(10, 75, 250, 20)
        self._mode_toggle.setFont(QFont("Consolas", 8))
        self._mode_toggle.setStyleSheet("color: rgb(255, 255, 255);")
        self._mode_toggle.setToolTip("Press once to start loop, press again to stop")
        self._mode_toggle.toggled.connect(self._on_mode_changed)

        add_buttons_group = QGroupBox("Add Actions", self.recorder_tab)
        add_buttons_group.setGeometry(20, 260, 270, 176)
        add_buttons_group.setFont(QFont("Consolas", 8, QFont.Bold))
        add_buttons_group.setStyleSheet("""
            QGroupBox {
                color: rgb(255, 255, 255);
                border: 1px solid rgb(60, 60, 60);
                border-radius: 5px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 2px 5px;
                background-color: rgb(0, 0, 0);
            }
        """)

        add_key_btn = QPushButton("⌨  Add Key Press", add_buttons_group)
        add_key_btn.setGeometry(10, 25, 250, 28)
        add_key_btn.setFont(QFont("Consolas", 8))
        add_key_btn.setStyleSheet("""
            QPushButton {
                background-color: rgb(45, 45, 45);
                color: rgb(255, 255, 255);
                padding: 6px;
                border: 1px solid rgb(80, 80, 80);
                border-radius: 3px;
                text-align: left;
                padding-left: 10px;
            }
            QPushButton:hover {
                background-color: rgb(60, 60, 60);
                border: 1px solid rgb(100, 100, 100);
            }
            QPushButton:pressed {
                background-color: rgb(70, 70, 70);
            }
        """)
        add_key_btn.clicked.connect(self._show_add_key_dialog)

        add_delay_btn = QPushButton("⏱  Add Delay", add_buttons_group)
        add_delay_btn.setGeometry(10, 61, 250, 28)
        add_delay_btn.setFont(QFont("Consolas", 8))
        add_delay_btn.setStyleSheet(add_key_btn.styleSheet())
        add_delay_btn.clicked.connect(self._show_add_delay_dialog)

        add_scroll_btn = QPushButton("🖱  Add Scroll", add_buttons_group)
        add_scroll_btn.setGeometry(10, 97, 250, 28)
        add_scroll_btn.setFont(QFont("Consolas", 8))
        add_scroll_btn.setStyleSheet(add_key_btn.styleSheet())
        add_scroll_btn.clicked.connect(self._show_add_scroll_dialog)

        import_btn = QPushButton("📥  Import", add_buttons_group)
        import_btn.setGeometry(10, 133, 122, 28)
        import_btn.setFont(QFont("Consolas", 8))
        import_btn.setStyleSheet(add_key_btn.styleSheet())
        import_btn.clicked.connect(self._import_macro)

        export_btn = QPushButton("📤  Export", add_buttons_group)
        export_btn.setGeometry(138, 133, 122, 28)
        export_btn.setFont(QFont("Consolas", 8))
        export_btn.setStyleSheet(add_key_btn.styleSheet())
        export_btn.clicked.connect(self._export_macro)

        actions_group = QGroupBox("Action Sequence", self.recorder_tab)
        actions_group.setGeometry(380, 20, 360, 385)
        actions_group.setFont(QFont("Consolas", 9, QFont.Bold))
        actions_group.setStyleSheet("""
            QGroupBox {
                color: rgb(255, 255, 255);
                border: 2px solid rgb(80, 80, 80);
                border-radius: 8px;
                padding-top: 20px;
                background-color: rgb(10, 10, 10);
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 2px 8px;
                background-color: rgb(0, 0, 0);
            }
        """)

        actions_scroll = QScrollArea(actions_group)
        actions_scroll.setGeometry(10, 25, 340, 350)
        actions_scroll.setWidgetResizable(True)
        actions_scroll.setStyleSheet("""
            QScrollArea {
                background-color: rgb(15, 15, 15);
                border: 1px solid rgb(60, 60, 60);
                border-radius: 5px;
            }
            QScrollBar:vertical {
                background-color: rgb(20, 20, 20);
                width: 12px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background-color: rgb(60, 60, 60);
                border-radius: 6px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: rgb(80, 80, 80);
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)

        actions_container = QWidget()
        actions_container.setStyleSheet("background-color: rgb(15, 15, 15);")
        self._recorder_actions_list = QVBoxLayout(actions_container)
        self._recorder_actions_list.setSpacing(4)
        self._recorder_actions_list.setContentsMargins(5, 5, 5, 5)
        self._recorder_actions_list.addStretch()
        actions_scroll.setWidget(actions_container)

        self._recorder_tab_groups = [name_group, mode_group, add_buttons_group, actions_group]

        self.TabWidget.insertTab(1, self.recorder_tab, "Custom Macros")

        self._current_recorder_slot = 0
        self._load_recorder_slot(0)

    def register_recorder_tab_fields(self, ui_controller):

        self._ui_controller = ui_controller

        if hasattr(self, '_recorder_name_field'):
            ui_controller.register_field(self._recorder_name_field)

    def _load_recorder_slot(self, slot_index):
        self._current_recorder_slot = slot_index
        slot_name = f"custom_macro_{slot_index + 1}"
        macro_data = self.settings_manager.get(slot_name, {})

        name = macro_data.get('name', f'Custom Macro {slot_index + 1}')
        self._recorder_name_field.blockSignals(True)
        self._recorder_name_field.setText(name)
        self._recorder_name_field.blockSignals(False)

        mode = macro_data.get('activation_mode', 'single')
        self._mode_single.blockSignals(True)
        self._mode_hold.blockSignals(True)
        self._mode_toggle.blockSignals(True)

        if mode == 'single':
            self._mode_single.setChecked(True)
        elif mode == 'hold':
            self._mode_hold.setChecked(True)
        else:
            self._mode_toggle.setChecked(True)

        self._mode_single.blockSignals(False)
        self._mode_hold.blockSignals(False)
        self._mode_toggle.blockSignals(False)

        self._populate_action_list(macro_data.get('sequence', []))

    def _populate_action_list(self, sequence):

        while self._recorder_actions_list.count() > 1:  

            item = self._recorder_actions_list.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for i, action in enumerate(sequence):
            widget = self._create_action_widget(action, i)
            self._recorder_actions_list.insertWidget(i, widget)

    def _create_action_widget(self, action, index):
        from PyQt5.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton
        from PyQt5.QtGui import QFont

        frame = QFrame()
        frame.setFixedHeight(32)
        frame.setStyleSheet("""
            QFrame {
                background-color: rgb(25, 25, 25);
                border: 1px solid rgb(50, 50, 50);
                border-radius: 4px;
                padding: 3px;
            }
        """)
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(8, 3, 8, 3)
        layout.setSpacing(8)

        icon_map = {'key': '⌨', 'delay': '⏱', 'scroll': '🖱'}
        icon_label = QLabel(icon_map.get(action['type'], ''))
        icon_label.setFont(QFont("Consolas", 9))
        icon_label.setStyleSheet("color: rgb(200, 200, 200);")
        layout.addWidget(icon_label)

        text = self._get_action_text(action)
        text_label = QLabel(text)
        text_label.setFont(QFont("Consolas", 8))
        text_label.setStyleSheet("color: rgb(220, 220, 220);")
        layout.addWidget(text_label)

        layout.addStretch()

        up_btn = QPushButton("↑")
        up_btn.setFont(QFont("Consolas", 8))
        up_btn.setFixedSize(22, 22)
        up_btn.clicked.connect(lambda: self._move_action_up(index))
        if index == 0:
            up_btn.setEnabled(False)

        down_btn = QPushButton("↓")
        down_btn.setFont(QFont("Consolas", 8))
        down_btn.setFixedSize(22, 22)
        down_btn.clicked.connect(lambda: self._move_action_down(index))

        edit_btn = QPushButton("Edit")
        edit_btn.setFont(QFont("Consolas", 7))
        edit_btn.setFixedSize(38, 22)
        edit_btn.clicked.connect(lambda: self._edit_action(index))

        delete_btn = QPushButton("Del")
        delete_btn.setFont(QFont("Consolas", 7))
        delete_btn.setFixedSize(32, 22)
        delete_btn.clicked.connect(lambda: self._delete_action(index))

        for btn in [up_btn, down_btn, edit_btn, delete_btn]:
            btn.setStyleSheet("""
                QPushButton {
                    background-color: rgb(45, 45, 45);
                    color: rgb(255, 255, 255);
                    padding: 2px;
                    border: 1px solid rgb(70, 70, 70);
                    border-radius: 3px;
                }
                QPushButton:hover {
                    background-color: rgb(60, 60, 60);
                    border: 1px solid rgb(90, 90, 90);
                }
                QPushButton:pressed {
                    background-color: rgb(70, 70, 70);
                }
                QPushButton:disabled {
                    background-color: rgb(25, 25, 25);
                    color: rgb(80, 80, 80);
                    border: 1px solid rgb(40, 40, 40);
                }
            """)

        layout.addWidget(up_btn)
        layout.addWidget(down_btn)
        layout.addWidget(edit_btn)
        layout.addWidget(delete_btn)

        frame.action_data = action
        frame.action_index = index

        return frame

    def _get_action_text(self, action):
        if action['type'] == 'key':
            return f"Key: {action['key']} x{action.get('count', 1)}"
        elif action['type'] == 'delay':
            return f"Delay: {action['duration']}ms"
        elif action['type'] == 'scroll':
            return f"Scroll: {action['direction'].title()} x{action.get('count', 1)}"
        return "Unknown"

    def _save_current_recorder_slot(self):
        slot_name = f"custom_macro_{self._current_recorder_slot + 1}"

        sequence = []
        for i in range(self._recorder_actions_list.count() - 1):  

            widget = self._recorder_actions_list.itemAt(i).widget()
            if widget and hasattr(widget, 'action_data'):
                sequence.append(widget.action_data)

        if self._mode_single.isChecked():
            mode = 'single'
        elif self._mode_hold.isChecked():
            mode = 'hold'
        else:
            mode = 'toggle'

        macro_data = {
            'name': self._recorder_name_field.text(),
            'activation_mode': mode,
            'sequence': sequence
        }

        self.settings_manager.set(slot_name, macro_data)

        self._update_custom_macro_label(self._current_recorder_slot, macro_data['name'])

    def _update_custom_macro_label(self, slot_index, new_name):
        field_name = f"custom_macro_{slot_index + 1}_key"
        if hasattr(self, '_custom_macro_labels') and field_name in self._custom_macro_labels:
            label = self._custom_macro_labels[field_name]
            label.setText(f"{new_name}:")

    def _on_slot_changed(self, index):
        self._save_current_recorder_slot()
        self._load_recorder_slot(index)

    def _on_name_changed(self, text):
        self._save_current_recorder_slot()

    def _on_mode_changed(self):
        self._save_current_recorder_slot()

    def _move_action_up(self, index):
        if index == 0:
            return

        sequence = []
        for i in range(self._recorder_actions_list.count() - 1):
            widget = self._recorder_actions_list.itemAt(i).widget()
            if widget and hasattr(widget, 'action_data'):
                sequence.append(widget.action_data)

        sequence[index], sequence[index - 1] = sequence[index - 1], sequence[index]

        self._populate_action_list(sequence)
        self._save_current_recorder_slot()

    def _move_action_down(self, index):
        sequence = []
        for i in range(self._recorder_actions_list.count() - 1):
            widget = self._recorder_actions_list.itemAt(i).widget()
            if widget and hasattr(widget, 'action_data'):
                sequence.append(widget.action_data)
        if index >= len(sequence) - 1:
            return

        sequence[index], sequence[index + 1] = sequence[index + 1], sequence[index]

        self._populate_action_list(sequence)
        self._save_current_recorder_slot()

    def _delete_action(self, index):
        sequence = []
        for i in range(self._recorder_actions_list.count() - 1):
            widget = self._recorder_actions_list.itemAt(i).widget()
            if widget and hasattr(widget, 'action_data'):
                sequence.append(widget.action_data)

        sequence.pop(index)

        self._populate_action_list(sequence)
        self._save_current_recorder_slot()

    def _edit_action(self, index):
        widget = self._recorder_actions_list.itemAt(index).widget()
        if not widget or not hasattr(widget, 'action_data'):
            return

        action = widget.action_data
        if action['type'] == 'key':
            self._show_edit_key_dialog(index, action)
        elif action['type'] == 'delay':
            self._show_edit_delay_dialog(index, action)
        elif action['type'] == 'scroll':
            self._show_edit_scroll_dialog(index, action)

    def _show_add_key_dialog(self):
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QSpinBox, QPushButton

        dialog = QDialog(self.recorder_tab)
        dialog.setWindowTitle("Add Key Press")
        dialog.setStyleSheet("""
            QDialog {
                background-color: rgb(0, 0, 0);
                color: rgb(255, 255, 255);
            }
            QLabel {
                color: rgb(255, 255, 255);
                font-family: Consolas;
                font-size: 9pt;
            }
        """)

        layout = QVBoxLayout(dialog)

        key_layout = QHBoxLayout()
        key_layout.addWidget(QLabel("Key:"))
        key_combo = QComboBox()

        keys = [

            'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M',
            'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z',

            '0', '1', '2', '3', '4', '5', '6', '7', '8', '9',

            'F1', 'F2', 'F3', 'F4', 'F5', 'F6', 'F7', 'F8', 'F9', 'F10', 'F11', 'F12',

            'NUM0', 'NUM1', 'NUM2', 'NUM3', 'NUM4', 'NUM5', 'NUM6', 'NUM7', 'NUM8', 'NUM9',
            'NUMPAD_MULTIPLY', 'NUMPAD_ADD', 'NUMPAD_SUBTRACT', 'NUMPAD_DECIMAL', 'NUMPAD_DIVIDE',

            'SPACE', 'ENTER', 'TAB', 'BACKSPACE', 'DELETE', 'INSERT',
            'ESC', 'CAPS_LOCK', 'NUM_LOCK', 'SCROLL_LOCK',

            'UP', 'DOWN', 'LEFT', 'RIGHT',

            'SHIFT', 'CTRL', 'ALT', 'WIN',

            'HOME', 'END', 'PAGE_UP', 'PAGE_DOWN',

            '-', '=', '[', ']', '\\',
            ';', "'", ',', '.', '/', '`'
        ]
        key_combo.addItems(keys)
        key_combo.setStyleSheet("""
            QComboBox {
                background-color: rgb(36, 36, 36);
                color: rgb(255, 255, 255);
                padding: 5px;
                border: 1px solid rgb(50, 50, 50);
            }
            QComboBox QAbstractItemView {
                background-color: rgb(36, 36, 36);
                color: rgb(255, 255, 255);
                selection-background-color: rgb(60, 60, 60);
            }
        """)
        key_layout.addWidget(key_combo)
        layout.addLayout(key_layout)

        count_layout = QHBoxLayout()
        count_layout.addWidget(QLabel("Count:"))
        count_spin = QSpinBox()
        count_spin.setRange(1, 99)
        count_spin.setValue(1)
        count_spin.setStyleSheet("""
            QSpinBox {
                background-color: rgb(36, 36, 36);
                color: rgb(255, 255, 255);
                padding: 5px;
                border: 1px solid rgb(50, 50, 50);
            }
        """)
        count_layout.addWidget(count_spin)
        layout.addLayout(count_layout)

        button_layout = QHBoxLayout()
        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(dialog.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(dialog.reject)
        for btn in [ok_btn, cancel_btn]:
            btn.setStyleSheet("""
                QPushButton {
                    background-color: rgb(36, 36, 36);
                    color: rgb(255, 255, 255);
                    padding: 8px;
                    border: 1px solid rgb(50, 50, 50);
                }
                QPushButton:hover {
                    background-color: rgb(50, 50, 50);
                }
            """)
        button_layout.addWidget(ok_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)

        if hasattr(self, '_ui_controller'):
            self._ui_controller.register_field(key_combo)

        if dialog.exec_():
            action = {
                'type': 'key',
                'key': key_combo.currentText(),
                'count': count_spin.value()
            }

            sequence = []
            for i in range(self._recorder_actions_list.count() - 1):
                widget = self._recorder_actions_list.itemAt(i).widget()
                if widget and hasattr(widget, 'action_data'):
                    sequence.append(widget.action_data)
            sequence.append(action)
            self._populate_action_list(sequence)
            self._save_current_recorder_slot()

    def _show_add_delay_dialog(self):
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QSpinBox, QPushButton

        dialog = QDialog(self.recorder_tab)
        dialog.setWindowTitle("Add Delay")
        dialog.setStyleSheet("""
            QDialog {
                background-color: rgb(0, 0, 0);
                color: rgb(255, 255, 255);
            }
            QLabel {
                color: rgb(255, 255, 255);
                font-family: Consolas;
                font-size: 9pt;
            }
        """)

        layout = QVBoxLayout(dialog)

        duration_layout = QHBoxLayout()
        duration_layout.addWidget(QLabel("Duration (ms):"))
        duration_spin = QSpinBox()
        duration_spin.setRange(0, 10000)
        duration_spin.setValue(500)
        duration_spin.setStyleSheet("""
            QSpinBox {
                background-color: rgb(36, 36, 36);
                color: rgb(255, 255, 255);
                font-family: Consolas;
                font-size: 9pt;
                padding: 5px;
                border: 1px solid rgb(50, 50, 50);
            }
            QSpinBox::up-button, QSpinBox::down-button {
                background-color: rgb(50, 50, 50);
                border: 1px solid rgb(70, 70, 70);
            }
            QSpinBox::up-button:hover, QSpinBox::down-button:hover {
                background-color: rgb(70, 70, 70);
            }
        """)
        duration_layout.addWidget(duration_spin)
        layout.addLayout(duration_layout)

        button_layout = QHBoxLayout()
        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(dialog.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(dialog.reject)
        for btn in [ok_btn, cancel_btn]:
            btn.setStyleSheet("""
                QPushButton {
                    background-color: rgb(36, 36, 36);
                    color: rgb(255, 255, 255);
                    font-family: Consolas;
                    font-size: 9pt;
                    padding: 8px;
                    border: 1px solid rgb(50, 50, 50);
                }
                QPushButton:hover {
                    background-color: rgb(50, 50, 50);
                }
            """)
        button_layout.addWidget(ok_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)

        if hasattr(self, '_ui_controller'):
            self._ui_controller.register_field(duration_spin)

        if dialog.exec_():
            action = {
                'type': 'delay',
                'duration': duration_spin.value()
            }
            sequence = []
            for i in range(self._recorder_actions_list.count() - 1):
                widget = self._recorder_actions_list.itemAt(i).widget()
                if widget and hasattr(widget, 'action_data'):
                    sequence.append(widget.action_data)
            sequence.append(action)
            self._populate_action_list(sequence)
            self._save_current_recorder_slot()

    def _show_add_scroll_dialog(self):
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QSpinBox, QPushButton

        dialog = QDialog(self.recorder_tab)
        dialog.setWindowTitle("Add Scroll")
        dialog.setStyleSheet("""
            QDialog {
                background-color: rgb(0, 0, 0);
                color: rgb(255, 255, 255);
            }
            QLabel {
                color: rgb(255, 255, 255);
                font-family: Consolas;
                font-size: 9pt;
            }
        """)

        layout = QVBoxLayout(dialog)

        dir_layout = QHBoxLayout()
        dir_layout.addWidget(QLabel("Direction:"))
        dir_combo = QComboBox()
        dir_combo.addItems(['up', 'down'])
        dir_combo.setStyleSheet("""
            QComboBox {
                background-color: rgb(36, 36, 36);
                color: rgb(255, 255, 255);
                font-family: Consolas;
                font-size: 9pt;
                padding: 5px;
                border: 1px solid rgb(50, 50, 50);
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox QAbstractItemView {
                background-color: rgb(36, 36, 36);
                color: rgb(255, 255, 255);
                selection-background-color: rgb(50, 50, 50);
            }
        """)
        dir_layout.addWidget(dir_combo)
        layout.addLayout(dir_layout)

        count_layout = QHBoxLayout()
        count_layout.addWidget(QLabel("Count:"))
        count_spin = QSpinBox()
        count_spin.setRange(1, 99)
        count_spin.setValue(1)
        count_spin.setStyleSheet("""
            QSpinBox {
                background-color: rgb(36, 36, 36);
                color: rgb(255, 255, 255);
                font-family: Consolas;
                font-size: 9pt;
                padding: 5px;
                border: 1px solid rgb(50, 50, 50);
            }
            QSpinBox::up-button, QSpinBox::down-button {
                background-color: rgb(50, 50, 50);
                border: 1px solid rgb(70, 70, 70);
            }
            QSpinBox::up-button:hover, QSpinBox::down-button:hover {
                background-color: rgb(70, 70, 70);
            }
        """)
        count_layout.addWidget(count_spin)
        layout.addLayout(count_layout)

        button_layout = QHBoxLayout()
        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(dialog.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(dialog.reject)
        for btn in [ok_btn, cancel_btn]:
            btn.setStyleSheet("""
                QPushButton {
                    background-color: rgb(36, 36, 36);
                    color: rgb(255, 255, 255);
                    font-family: Consolas;
                    font-size: 9pt;
                    padding: 8px;
                    border: 1px solid rgb(50, 50, 50);
                }
                QPushButton:hover {
                    background-color: rgb(50, 50, 50);
                }
            """)
        button_layout.addWidget(ok_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)

        if hasattr(self, '_ui_controller'):
            self._ui_controller.register_field(dir_combo)

        if dialog.exec_():
            action = {
                'type': 'scroll',
                'direction': dir_combo.currentText(),
                'count': count_spin.value()
            }
            sequence = []
            for i in range(self._recorder_actions_list.count() - 1):
                widget = self._recorder_actions_list.itemAt(i).widget()
                if widget and hasattr(widget, 'action_data'):
                    sequence.append(widget.action_data)
            sequence.append(action)
            self._populate_action_list(sequence)
            self._save_current_recorder_slot()

    def _show_edit_key_dialog(self, index, action):
        """Show dialog to edit key press action."""
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QSpinBox, QPushButton

        dialog = QDialog(self.recorder_tab)
        dialog.setWindowTitle("Edit Key Press")
        dialog.setStyleSheet("""
            QDialog {
                background-color: rgb(0, 0, 0);
                color: rgb(255, 255, 255);
            }
            QLabel {
                color: rgb(255, 255, 255);
                font-family: Consolas;
                font-size: 9pt;
            }
        """)

        layout = QVBoxLayout(dialog)

        key_layout = QHBoxLayout()
        key_layout.addWidget(QLabel("Key:"))
        key_combo = QComboBox()

        keys = [

            'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M',
            'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z',

            '0', '1', '2', '3', '4', '5', '6', '7', '8', '9',

            'F1', 'F2', 'F3', 'F4', 'F5', 'F6', 'F7', 'F8', 'F9', 'F10', 'F11', 'F12',

            'NUM0', 'NUM1', 'NUM2', 'NUM3', 'NUM4', 'NUM5', 'NUM6', 'NUM7', 'NUM8', 'NUM9',
            'NUMPAD_MULTIPLY', 'NUMPAD_ADD', 'NUMPAD_SUBTRACT', 'NUMPAD_DECIMAL', 'NUMPAD_DIVIDE',

            'SPACE', 'ENTER', 'TAB', 'BACKSPACE', 'DELETE', 'INSERT',
            'ESC', 'CAPS_LOCK', 'NUM_LOCK', 'SCROLL_LOCK',

            'UP', 'DOWN', 'LEFT', 'RIGHT',

            'SHIFT', 'CTRL', 'ALT', 'WIN',

            'HOME', 'END', 'PAGE_UP', 'PAGE_DOWN',

            '-', '=', '[', ']', '\\',
            ';', "'", ',', '.', '/', '`'
        ]
        key_combo.addItems(keys)
        key_combo.setCurrentText(action['key'])
        key_combo.setStyleSheet("""
            QComboBox {
                background-color: rgb(36, 36, 36);
                color: rgb(255, 255, 255);
                font-family: Consolas;
                font-size: 9pt;
                padding: 5px;
                border: 1px solid rgb(50, 50, 50);
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox QAbstractItemView {
                background-color: rgb(36, 36, 36);
                color: rgb(255, 255, 255);
                selection-background-color: rgb(50, 50, 50);
            }
        """)
        key_layout.addWidget(key_combo)
        layout.addLayout(key_layout)

        count_layout = QHBoxLayout()
        count_layout.addWidget(QLabel("Count:"))
        count_spin = QSpinBox()
        count_spin.setRange(1, 99)
        count_spin.setValue(action.get('count', 1))
        count_spin.setStyleSheet("""
            QSpinBox {
                background-color: rgb(36, 36, 36);
                color: rgb(255, 255, 255);
                font-family: Consolas;
                font-size: 9pt;
                padding: 5px;
                border: 1px solid rgb(50, 50, 50);
            }
            QSpinBox::up-button, QSpinBox::down-button {
                background-color: rgb(50, 50, 50);
                border: 1px solid rgb(70, 70, 70);
            }
            QSpinBox::up-button:hover, QSpinBox::down-button:hover {
                background-color: rgb(70, 70, 70);
            }
        """)
        count_layout.addWidget(count_spin)
        layout.addLayout(count_layout)

        button_layout = QHBoxLayout()
        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(dialog.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(dialog.reject)
        for btn in [ok_btn, cancel_btn]:
            btn.setStyleSheet("""
                QPushButton {
                    background-color: rgb(36, 36, 36);
                    color: rgb(255, 255, 255);
                    font-family: Consolas;
                    font-size: 9pt;
                    padding: 8px;
                    border: 1px solid rgb(50, 50, 50);
                }
                QPushButton:hover {
                    background-color: rgb(50, 50, 50);
                }
            """)
        button_layout.addWidget(ok_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)

        if hasattr(self, '_ui_controller'):
            self._ui_controller.register_field(key_combo)

        if dialog.exec_():

            sequence = []
            for i in range(self._recorder_actions_list.count() - 1):
                widget = self._recorder_actions_list.itemAt(i).widget()
                if widget and hasattr(widget, 'action_data'):
                    sequence.append(widget.action_data)
            sequence[index] = {
                'type': 'key',
                'key': key_combo.currentText(),
                'count': count_spin.value()
            }
            self._populate_action_list(sequence)
            self._save_current_recorder_slot()

    def _show_edit_delay_dialog(self, index, action):
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QSpinBox, QPushButton

        dialog = QDialog(self.recorder_tab)
        dialog.setWindowTitle("Edit Delay")
        dialog.setStyleSheet("""
            QDialog {
                background-color: rgb(0, 0, 0);
                color: rgb(255, 255, 255);
            }
            QLabel {
                color: rgb(255, 255, 255);
                font-family: Consolas;
                font-size: 9pt;
            }
        """)

        layout = QVBoxLayout(dialog)

        duration_layout = QHBoxLayout()
        duration_layout.addWidget(QLabel("Duration (ms):"))
        duration_spin = QSpinBox()
        duration_spin.setRange(0, 10000)
        duration_spin.setValue(action['duration'])
        duration_spin.setStyleSheet("""
            QSpinBox {
                background-color: rgb(36, 36, 36);
                color: rgb(255, 255, 255);
                font-family: Consolas;
                font-size: 9pt;
                padding: 5px;
                border: 1px solid rgb(50, 50, 50);
            }
            QSpinBox::up-button, QSpinBox::down-button {
                background-color: rgb(50, 50, 50);
                border: 1px solid rgb(70, 70, 70);
            }
            QSpinBox::up-button:hover, QSpinBox::down-button:hover {
                background-color: rgb(70, 70, 70);
            }
        """)
        duration_layout.addWidget(duration_spin)
        layout.addLayout(duration_layout)

        button_layout = QHBoxLayout()
        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(dialog.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(dialog.reject)
        for btn in [ok_btn, cancel_btn]:
            btn.setStyleSheet("""
                QPushButton {
                    background-color: rgb(36, 36, 36);
                    color: rgb(255, 255, 255);
                    font-family: Consolas;
                    font-size: 9pt;
                    padding: 8px;
                    border: 1px solid rgb(50, 50, 50);
                }
                QPushButton:hover {
                    background-color: rgb(50, 50, 50);
                }
            """)
        button_layout.addWidget(ok_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)

        if hasattr(self, '_ui_controller'):
            self._ui_controller.register_field(duration_spin)

        if dialog.exec_():
            sequence = []
            for i in range(self._recorder_actions_list.count() - 1):
                widget = self._recorder_actions_list.itemAt(i).widget()
                if widget and hasattr(widget, 'action_data'):
                    sequence.append(widget.action_data)
            sequence[index] = {
                'type': 'delay',
                'duration': duration_spin.value()
            }
            self._populate_action_list(sequence)
            self._save_current_recorder_slot()

    def _show_edit_scroll_dialog(self, index, action):
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QSpinBox, QPushButton

        dialog = QDialog(self.recorder_tab)
        dialog.setWindowTitle("Edit Scroll")
        dialog.setStyleSheet("""
            QDialog {
                background-color: rgb(0, 0, 0);
                color: rgb(255, 255, 255);
            }
            QLabel {
                color: rgb(255, 255, 255);
                font-family: Consolas;
                font-size: 9pt;
            }
        """)

        layout = QVBoxLayout(dialog)

        dir_layout = QHBoxLayout()
        dir_layout.addWidget(QLabel("Direction:"))
        dir_combo = QComboBox()
        dir_combo.addItems(['up', 'down'])
        dir_combo.setCurrentText(action['direction'])
        dir_combo.setStyleSheet("""
            QComboBox {
                background-color: rgb(36, 36, 36);
                color: rgb(255, 255, 255);
                font-family: Consolas;
                font-size: 9pt;
                padding: 5px;
                border: 1px solid rgb(50, 50, 50);
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox QAbstractItemView {
                background-color: rgb(36, 36, 36);
                color: rgb(255, 255, 255);
                selection-background-color: rgb(50, 50, 50);
            }
        """)
        dir_layout.addWidget(dir_combo)
        layout.addLayout(dir_layout)

        count_layout = QHBoxLayout()
        count_layout.addWidget(QLabel("Count:"))
        count_spin = QSpinBox()
        count_spin.setRange(1, 99)
        count_spin.setValue(action.get('count', 1))
        count_spin.setStyleSheet("""
            QSpinBox {
                background-color: rgb(36, 36, 36);
                color: rgb(255, 255, 255);
                font-family: Consolas;
                font-size: 9pt;
                padding: 5px;
                border: 1px solid rgb(50, 50, 50);
            }
            QSpinBox::up-button, QSpinBox::down-button {
                background-color: rgb(50, 50, 50);
                border: 1px solid rgb(70, 70, 70);
            }
            QSpinBox::up-button:hover, QSpinBox::down-button:hover {
                background-color: rgb(70, 70, 70);
            }
        """)
        count_layout.addWidget(count_spin)
        layout.addLayout(count_layout)

        button_layout = QHBoxLayout()
        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(dialog.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(dialog.reject)
        for btn in [ok_btn, cancel_btn]:
            btn.setStyleSheet("""
                QPushButton {
                    background-color: rgb(36, 36, 36);
                    color: rgb(255, 255, 255);
                    font-family: Consolas;
                    font-size: 9pt;
                    padding: 8px;
                    border: 1px solid rgb(50, 50, 50);
                }
                QPushButton:hover {
                    background-color: rgb(50, 50, 50);
                }
            """)
        button_layout.addWidget(ok_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)

        if hasattr(self, '_ui_controller'):
            self._ui_controller.register_field(dir_combo)

        if dialog.exec_():
            sequence = []
            for i in range(self._recorder_actions_list.count() - 1):
                widget = self._recorder_actions_list.itemAt(i).widget()
                if widget and hasattr(widget, 'action_data'):
                    sequence.append(widget.action_data)
            sequence[index] = {
                'type': 'scroll',
                'direction': dir_combo.currentText(),
                'count': count_spin.value()
            }
            self._populate_action_list(sequence)
            self._save_current_recorder_slot()

    def _encode_macro_to_string(self, macro_data):
        try:

            name = macro_data.get('name', 'Unnamed Macro')
            mode = macro_data.get('activation_mode', 'single')
            sequence = macro_data.get('sequence', [])

            escaped_name = name.replace('\\', '\\\\').replace('|', '\\|').replace(';', '\\;').replace(':', '\\:')

            mode_map = {'single': 'S', 'hold': 'H', 'toggle': 'T'}
            mode_code = mode_map.get(mode, 'S')

            action_strings = []
            for action in sequence:
                action_type = action.get('type')

                if action_type == 'key':
                    key = action.get('key', '')
                    count = action.get('count', 1)
                    action_strings.append(f"K:{key}:{count}")

                elif action_type == 'delay':
                    duration = action.get('duration', 0)
                    action_strings.append(f"D:{duration}")

                elif action_type == 'scroll':
                    direction = action.get('direction', 'up')
                    count = action.get('count', 1)
                    action_strings.append(f"S:{direction}:{count}")

            encoded = f"GTAUTILS:{escaped_name}|{mode_code}|{';'.join(action_strings)}"
            return encoded

        except Exception as e:
            print(f"ERROR encoding macro: {e}")
            return None

    def _decode_macro_from_string(self, encoded_string):
        try:

            if not encoded_string.startswith('GTAUTILS:'):
                return None

            encoded_string = encoded_string[9:]  

            parts = self._split_preserving_escapes(encoded_string, '|')

            if len(parts) < 2:
                return None

            name = self._unescape_string(parts[0])

            mode_map = {'S': 'single', 'H': 'hold', 'T': 'toggle'}
            mode = mode_map.get(parts[1], 'single')

            sequence = []
            if len(parts) > 2 and parts[2]:
                action_strings = parts[2].split(';')

                for action_str in action_strings:
                    if not action_str:
                        continue

                    action_parts = action_str.split(':')
                    action_type = action_parts[0]

                    if action_type == 'K' and len(action_parts) >= 3:

                        sequence.append({
                            'type': 'key',
                            'key': action_parts[1],
                            'count': int(action_parts[2])
                        })

                    elif action_type == 'D' and len(action_parts) >= 2:

                        sequence.append({
                            'type': 'delay',
                            'duration': int(action_parts[1])
                        })

                    elif action_type == 'S' and len(action_parts) >= 3:

                        sequence.append({
                            'type': 'scroll',
                            'direction': action_parts[1],
                            'count': int(action_parts[2])
                        })

            return {
                'name': name,
                'activation_mode': mode,
                'sequence': sequence
            }

        except Exception as e:
            print(f"ERROR decoding macro: {e}")
            return None

    def _split_preserving_escapes(self, text, delimiter):
        result = []
        current = []
        i = 0
        while i < len(text):
            if text[i] == '\\' and i + 1 < len(text):
                current.append(text[i:i+2])
                i += 2
            elif text[i] == delimiter:
                result.append(''.join(current))
                current = []
                i += 1
            else:
                current.append(text[i])
                i += 1
        result.append(''.join(current))
        return result

    def _unescape_string(self, text):
        return text.replace('\\|', '|').replace('\\;', ';').replace('\\:', ':').replace('\\\\', '\\')

    def _export_macro(self):
        try:

            slot_index = self._current_recorder_slot
            slot_name = f"custom_macro_{slot_index + 1}"
            macro_data = self.settings_manager.get(slot_name, {})

            if not macro_data or not macro_data.get('sequence'):
                self._show_feedback_message("No macro to export", "warning")
                return

            encoded = self._encode_macro_to_string(macro_data)
            if not encoded:
                self._show_feedback_message("Failed to encode macro", "error")
                return

            from PyQt5.QtWidgets import QApplication
            clipboard = QApplication.clipboard()
            clipboard.setText(encoded)

            self._show_feedback_message(f"Exported: {macro_data.get('name', 'Macro')}", "success")
            print(f"Exported macro to clipboard: {encoded}")

        except Exception as e:
            print(f"ERROR exporting macro: {e}")
            self._show_feedback_message("Export failed", "error")

    def _import_macro(self):
        try:

            from PyQt5.QtWidgets import QApplication
            clipboard = QApplication.clipboard()
            encoded = clipboard.text().strip()

            if not encoded:
                self._show_feedback_message("Clipboard is empty", "warning")
                return

            if not encoded.startswith('GTAUTILS:'):
                self._show_feedback_message("Not a valid macro string", "warning")
                return

            macro_data = self._decode_macro_from_string(encoded)
            if not macro_data:
                self._show_feedback_message("Invalid macro format", "error")
                return

            if not self._validate_macro_sequence(macro_data.get('sequence', [])):
                self._show_feedback_message("Macro contains invalid actions", "error")
                return

            slot_index = self._current_recorder_slot
            slot_name = f"custom_macro_{slot_index + 1}"
            self.settings_manager.set(slot_name, macro_data)

            self._load_recorder_slot(slot_index)

            self._show_feedback_message(f"Imported: {macro_data.get('name', 'Macro')}", "success")
            print(f"Imported macro from clipboard: {encoded}")

        except Exception as e:
            print(f"ERROR importing macro: {e}")
            self._show_feedback_message("Import failed", "error")

    def _validate_macro_sequence(self, sequence):
        valid_keys = [
            'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M',
            'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z',
            '0', '1', '2', '3', '4', '5', '6', '7', '8', '9',
            'F1', 'F2', 'F3', 'F4', 'F5', 'F6', 'F7', 'F8', 'F9', 'F10', 'F11', 'F12',
            'NUM0', 'NUM1', 'NUM2', 'NUM3', 'NUM4', 'NUM5', 'NUM6', 'NUM7', 'NUM8', 'NUM9',
            'NUMPAD_MULTIPLY', 'NUMPAD_ADD', 'NUMPAD_SUBTRACT', 'NUMPAD_DECIMAL', 'NUMPAD_DIVIDE',
            'SPACE', 'ENTER', 'TAB', 'BACKSPACE', 'DELETE', 'INSERT',
            'ESC', 'CAPS_LOCK', 'NUM_LOCK', 'SCROLL_LOCK',
            'UP', 'DOWN', 'LEFT', 'RIGHT',
            'SHIFT', 'CTRL', 'ALT', 'WIN',
            'HOME', 'END', 'PAGE_UP', 'PAGE_DOWN',
            '-', '=', '[', ']', '\\', ';', "'", ',', '.', '/', '`'
        ]

        for action in sequence:
            action_type = action.get('type')

            if action_type == 'key':
                key = action.get('key')
                if key not in valid_keys:
                    print(f"Invalid key: {key}")
                    return False

            elif action_type == 'delay':
                duration = action.get('duration', 0)
                if not isinstance(duration, int) or duration < 0 or duration > 60000:
                    print(f"Invalid delay duration: {duration}")
                    return False

            elif action_type == 'scroll':
                direction = action.get('direction')
                if direction not in ['up', 'down']:
                    print(f"Invalid scroll direction: {direction}")
                    return False

        return True

    def _show_feedback_message(self, message, msg_type="info"):
        from PyQt5.QtWidgets import QLabel
        from PyQt5.QtCore import QTimer, Qt
        from PyQt5.QtGui import QFont

        colors = {
            'success': 'rgb(0, 200, 0)',
            'warning': 'rgb(255, 165, 0)',
            'error': 'rgb(255, 0, 0)',
            'info': 'rgb(255, 255, 255)'
        }

        if not hasattr(self, '_feedback_label'):
            self._feedback_label = QLabel(self.recorder_tab)
            self._feedback_label.setGeometry(300, 260, 420, 30)
            self._feedback_label.setFont(QFont("Consolas", 9, QFont.Bold))
            self._feedback_label.setAlignment(Qt.AlignCenter)

        self._feedback_label.setText(message)
        self._feedback_label.setStyleSheet(f"""
            QLabel {{
                color: {colors.get(msg_type, colors['info'])};
                background-color: rgba(40, 40, 40, 200);
                border: 1px solid {colors.get(msg_type, colors['info'])};
                border-radius: 5px;
                padding: 5px;
            }}
        """)
        self._feedback_label.show()

        QTimer.singleShot(3000, self._feedback_label.hide)

    def togglebutton(self):
        self.macro_executor.emergency_stop_all()

        current = is_script_running()
        new_state = not current
        set_script_running(new_state)

        if new_state:

            self.status_button.setText("Running...")
            self.status_button.setStyleSheet("color: rgb(255, 255, 255);\n"
                                            "background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:1, stop:0 rgba(0, 100, 0, 255), stop:1 rgba(0, 200, 0, 255));")
            print("Script enabled")
        else:

            self.status_button.setText("Paused")
            self.status_button.setStyleSheet("color: rgb(255, 255, 255);\n"
                                            "background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:1, stop:0 rgba(100, 0, 0, 255), stop:1 rgba(200, 0, 0, 255));")
            print("Script paused")

    def retranslateUi(self, GUI):
        _translate = QtCore.QCoreApplication.translate
        GUI.setWindowTitle(_translate("GUI", "GTA UTILS | github.com/conspiracy1337/gta-utils"))
        self.GithubBox.setTitle(_translate("GUI", "github.com/conspiracy1337/gta-utils"))
        self.headline.setText(_translate("GUI", "GTA UTILS V1"))
        self.select_unarmed_label.setTitle(_translate("GUI", "Select Unarmed Key"))
        self.select_unarmed_key.setPlaceholderText(_translate("GUI", "Enter Hotkey"))
        self.select_unarmed_key.setToolTip("Key to select fists. Needed for Rebuy Ammo")
        self.phone_label.setTitle(_translate("GUI", "Phone Button *"))
        self.phone_key.setPlaceholderText(_translate("GUI", "Enter Hotkey"))
        self.phone_key.setToolTip("Specify the button that shows the phone. *IMPORTANT*")
        self.lester_up_count_label.setTitle(_translate("GUI", "Lester UP Count *"))
        self.lester_up_count_value.setPlaceholderText(_translate("GUI", "Enter Count"))
        self.lester_up_count_value.setToolTip("How often you need to press UP in the phone contacts list to reach Lester. *IMPORTANT*")
        self.mors_up_count_label.setTitle(_translate("GUI", "Mors UP Count *"))
        self.mors_up_count_value.setPlaceholderText(_translate("GUI", "Enter Count"))
        self.mors_up_count_value.setToolTip("How often you need to press UP in the phone contacts list to reach Mors Mutual Insurance. *IMPORTANT*")
        self.mechanic_up_count_label.setTitle(_translate("GUI", "Mechanic UP Count *"))
        self.mechanic_up_count_value.setPlaceholderText(_translate("GUI", "Enter Count"))
        self.mechanic_up_count_value.setToolTip("How often you need to press UP in the phone contacts list to reach the Mechanic. *IMPORTANT*")
        self.settings_button.setText(_translate("GUI", "Open Settings"))
        self.status_button.setText(_translate("GUI", "Running..."))
        self.TabWidget.setTabText(self.TabWidget.indexOf(self.tab_1), _translate("GUI", "Settings"))
        self.solo_public_session_button.setText(_translate("GUI", "Solo Public Session"))
        self.solo_public_session_button.setToolTip("Puts you into a Solo Public Session (freezes GTA for 10 seconds)")
        self.kick_to_singleplayer_button.setText(_translate("GUI", "Disable Network Adapter *"))
        self.kick_to_singleplayer_button.setToolTip("Disables/enables your network adapter (affects entire PC). Click to toggle. *REQUIRES ADMIN PRIVILEGES*")
        self.kill_gta_process_button.setText(_translate("GUI", "Kill GTA Process"))
        self.kill_gta_process_button.setToolTip("Forcefully stops GTA")
        self.TabWidget.setTabText(self.TabWidget.indexOf(self.tab_2), _translate("GUI", "Quitter"))
        self.toggle_crosshair_label.setTitle(_translate("GUI", "Toggle Crosshair"))
        self.toggle_crosshair_key.setPlaceholderText(_translate("GUI", "Enter Hotkey"))
        self.toggle_crosshair_key.setToolTip("Toggles the Crosshair Overlay. *Does NOT work in FULLSCREEN EXCLUSIVE*")
        self.windowed_button.setText(_translate("GUI", "Windowed"))
        self.windowed_button.setToolTip("Preset for Windowed Mode")
        self.borderless_button.setText(_translate("GUI", "Borderless"))
        self.borderless_button.setToolTip("Preset for Borderless Mode / Centers the Crosshair")
        self.dot_button.setText(_translate("GUI", "Dot Crosshair"))
        self.dot_button.setToolTip("Preset for a small Dot Crosshair")
        self.custom_button.setText(_translate("GUI", "Custom Image"))
        self.custom_button.setToolTip("Select a custom Crosshair Image")
        self.offset_button.setText(_translate("GUI", "Custom Offset"))
        self.offset_button.setToolTip("Select a custom Offset for the Crosshair")
        self.color_button.setText(_translate("GUI", "Color"))
        self.PreviewBox.setTitle(_translate("GUI", "Crosshair Preview"))
        self.TabWidget.setTabText(self.TabWidget.indexOf(self.tab_6), _translate("GUI", "Crosshair"))
        self.TabWidget.setTabText(self.TabWidget.indexOf(self.tab_7), _translate("GUI", "Logs"))

    def animate_rgb(self, GUI):
        self.Rc, self.Gc, self.Bc = 255, 0, 0
        self.step = 5

        self.timer = QtCore.QTimer(GUI)
        self.timer.timeout.connect(self.rgb_timer)
        self.timer.start(100)  

    def rgb_timer(self):
        if self.Rc == 255 and self.Gc < 255 and self.Bc == 0:
            self.Gc += self.step
        elif self.Rc > 0 and self.Gc == 255 and self.Bc == 0:
            self.Rc -= self.step
        elif self.Rc == 0 and self.Gc == 255 and self.Bc < 255:
            self.Bc += self.step
        elif self.Rc == 0 and self.Gc > 0 and self.Bc == 255:
            self.Gc -= self.step
        elif self.Rc < 255 and self.Gc == 0 and self.Bc == 255:
            self.Rc += self.step
        elif self.Rc == 255 and self.Gc == 0 and self.Bc > 0:
            self.Bc -= self.step

        self.headline.setStyleSheet(f"color: rgb({self.Rc}, {self.Gc}, {self.Bc});")

        if hasattr(self, '_macros_tab_groups'):
            for group_box in self._macros_tab_groups:
                group_box.setStyleSheet(f"""
                    QGroupBox {{
                        color: rgb({self.Rc}, {self.Gc}, {self.Bc});
                        border: none;
                        margin-top: 10px;
                        padding: 10px;
                    }}
                    QGroupBox::title {{
                        subcontrol-origin: margin;
                        subcontrol-position: top left;
                        padding: 0 5px;
                    }}
                """)

        if hasattr(self, '_recorder_tab_groups'):
            for group_box in self._recorder_tab_groups:
                group_box.setStyleSheet(f"""
                    QGroupBox {{
                        color: rgb({self.Rc}, {self.Gc}, {self.Bc});
                        font-weight: bold;
                        border: none;
                    }}
                """)

        if hasattr(self, '_macros_tab_scroll'):
            self._macros_tab_scroll.setStyleSheet(f"""
                QScrollArea {{
                    background-color: rgb(0, 0, 0);
                    color: rgb(255, 255, 255);
                    border: none;
                }}
                QScrollBar:vertical {{
                    background: #1a1a1a;
                    width: 12px;
                }}
                QScrollBar::handle:vertical {{
                    background: rgb({self.Rc}, {self.Gc}, {self.Bc});
                    min-height: 20px;
                    border-radius: 6px;
                }}
            """)

        if hasattr(self, '_rainbow_fields'):
            color = f"rgb({self.Rc}, {self.Gc}, {self.Bc})"
            for field in self._rainbow_fields:

                if field._is_hovered or field.hasFocus():
                    field.setStyleSheet(f"""
                        QLineEdit {{
                            color: {color};
                            background-color: transparent;
                            border: none;
                            padding: 2px;
                        }}
                        QToolTip {{
                            color: black;
                            background-color: white;
                            border: 1px solid black;
                        }}
                    """)

                if field.hasFocus() and field._associated_label:
                    field._associated_label.setStyleSheet(f"color: {color};")

        self.update_firewall_button_state()

    def update_firewall_button_state(self):
        from process_utils import ProcessUtils

        if not ProcessUtils.is_running_as_admin():
            self.kick_to_singleplayer_button.setText("Disable Network Adapter (No Admin)")
            self.kick_to_singleplayer_button.setEnabled(False)
            self.kick_to_singleplayer_button.setStyleSheet(
                "QPushButton { "
                "background-color: rgb(40, 40, 40); "
                "color: rgb(120, 120, 120); "
                "border: 2px solid rgb(80, 80, 80); "
                "} "
                "QToolTip { "
                "color: black; "
                "background-color: white; "
                "border: 1px solid black; "
                "}"
            )
            return

        gta_process = ProcessUtils.find_gta_process()
        if not gta_process:
            self.kick_to_singleplayer_button.setText("Disable Network Adapter *")
            self.kick_to_singleplayer_button.setEnabled(False)
            self.kick_to_singleplayer_button.setStyleSheet(
                "QPushButton { "
                "background-color: rgb(40, 40, 40); "
                "color: rgb(120, 120, 120); "
                "border: 2px solid rgb(80, 80, 80); "
                "} "
                "QToolTip { "
                "color: black; "
                "background-color: white; "
                "border: 1px solid black; "
                "}"
            )
            return

        self.kick_to_singleplayer_button.setEnabled(True)
        is_blocked = ProcessUtils.get_internet_block_status()

        if is_blocked:

            self.kick_to_singleplayer_button.setText("Enable Network Adapter *")
            self.kick_to_singleplayer_button.setStyleSheet(
                "QPushButton { "
                "background-color: rgb(150, 30, 30); "  

                "color: rgb(255, 255, 255); "
                "border: 2px solid rgb(200, 50, 50); "
                "} "
                "QPushButton:hover { "
                "background-color: rgb(180, 50, 50); "  

                "} "
                "QToolTip { "
                "color: black; "
                "background-color: white; "
                "border: 1px solid black; "
                "}"
            )
        else:

            self.kick_to_singleplayer_button.setText("Disable Network Adapter *")
            self.kick_to_singleplayer_button.setStyleSheet(
                "QPushButton { "
                "background-color: rgb(50, 50, 50); "  

                "color: rgb(255, 255, 255); "
                "border: 2px solid rgb(100, 100, 100); "
                "} "
                "QPushButton:hover { "
                "background-color: rgb(70, 70, 70); "
                "} "
                "QToolTip { "
                "color: black; "
                "background-color: white; "
                "border: 1px solid black; "
                "}"
            )

    def open_settings(self):
        appdata_path = os.getenv('APPDATA')
        gta_utils_path = os.path.join(appdata_path, 'cns', 'gta-utils')
        if os.path.exists(gta_utils_path):
            os.startfile(gta_utils_path)
        else:
            print(f"Directory {gta_utils_path} does not exist.")

class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()

        self.ui = Ui_GUI()
        self.ui.setupUi(self)

        QtWidgets.QApplication.instance().setStyleSheet("""
            QToolTip {
                color: black;
                background-color: white;
                border: 1px solid black;
            }
        """)

        print("Initializing log redirection...")

        self.stdout_redirector = LogRedirector(sys.stdout)
        self.stderr_redirector = LogRedirector(sys.stderr)

        self.stdout_redirector.log_signal.connect(self.ui.log_widget.append_log)
        self.stderr_redirector.log_signal.connect(self.ui.log_widget.append_log)

        sys.stdout = self.stdout_redirector
        sys.stderr = self.stderr_redirector

        print("Log redirection active - all messages appear in Logs tab")

        try:
            from pathlib import Path
            icon_path = Path(__file__).parent / "appicon.ico"
            if icon_path.exists():
                self.setWindowIcon(QtGui.QIcon(str(icon_path)))
            else:

                if getattr(sys, 'frozen', False):
                    icon_path = Path(sys._MEIPASS) / "appicon.ico"
                    if icon_path.exists():
                        self.setWindowIcon(QtGui.QIcon(str(icon_path)))
        except Exception as e:
            print(f"Warning: Could not set window icon: {e}")

        print("Initializing modules...")
        self.settings_manager = SettingsManager()

        self._remove_duplicate_keybinds()

        for i in range(1, 4):
            slot_name = f'custom_macro_{i}'
            if not self.settings_manager.get(slot_name):
                self.settings_manager.set(slot_name, {
                    'name': f'Custom Macro {i}',
                    'activation_mode': 'single',
                    'sequence': []
                }, immediate=True)

            hotkey_name = f'{slot_name}_key'
            if not self.settings_manager.get(hotkey_name):
                self.settings_manager.set(hotkey_name, '', immediate=True)

        self.key_simulator = KeySimulator()
        self.macro_executor = MacroExecutor(self.key_simulator, self.settings_manager)

        self.ui.macro_executor = self.macro_executor

        self.ui._create_macros_tab_editable(self.settings_manager)

        self.ui._create_recorder_tab(self.settings_manager)

        self.ui.TabWidget.setCurrentIndex(0)

        self.ui.solo_public_session_button.clicked.connect(lambda: self.macro_executor.execute('solo_public_session_key'))
        self.ui.kick_to_singleplayer_button.clicked.connect(lambda: self.macro_executor.execute('kick_to_singleplayer_key'))
        self.ui.kill_gta_process_button.clicked.connect(lambda: self.macro_executor.execute('kill_gta_process_key'))

        self.macro_executor.set_script_running_checker(is_script_running)

        self.hotkey_manager = HotkeyManager()
        self.hotkey_manager.set_macro_executor_reference(self.macro_executor)
        self.ui_controller = UIController(self.ui, self.settings_manager, self.hotkey_manager)

        self.ui_controller.set_reregister_callback(self._reregister_hotkey)

        if hasattr(self.ui, '_macros_tab_fields'):
            self.ui_controller.register_macros_tab_fields(self.ui._macros_tab_fields)

        if hasattr(self.ui, 'register_recorder_tab_fields'):
            self.ui.register_recorder_tab_fields(self.ui_controller)

        self._register_all_hotkeys()

        self.hotkey_manager.start()

        try:
            self.update_manager = check_for_updates_silent(self)
            print("Auto-updater initialized")
        except Exception as e:
            print(f"Auto-updater failed to initialize: {e}")

        print("GTA Utils ready!")

    def _remove_duplicate_keybinds(self):
        print("Checking for duplicate keybinds...")

        all_key_fields = [
            'toggle_script_key', 'phone_key', 'ceo_buzzard_key', 'spawn_mc_bike_key',
            'request_sparrow_key', 'return_sparrow_key', 'call_mechanic_key', 'mors_repair_all_key',
            'ghost_organization_key', 'lester_off_radar_key', 'ceo_bribe_authorities_key',
            'cops_turn_blind_eye_key', 'drop_bst_key', 'remove_stars_key',
            'quit_and_rejoin_ceo_key', 'reequip_outfit_key', 'activate_thermal_key',
            'vehicle_thermal_key', 'rebuy_ammo_key', 'open_snacks_key',
            'toggle_crosshair_key', 'ceo_outfit_toggle_key', 'solo_public_session_key',
            'kick_to_singleplayer_key', 'kill_gta_process_key'
        ]

        seen_combos = {}  

        duplicates_removed = []

        for field_name in all_key_fields:
            key_combo = self.settings_manager.get(field_name, "")
            if not key_combo:
                continue  

            normalized_combo = key_combo.upper().strip()

            if normalized_combo in seen_combos:

                first_field = seen_combos[normalized_combo]
                print(f"WARNING: Duplicate keybind '{key_combo}' found on '{field_name}' (already used by '{first_field}')")
                print(f"  -> Removing duplicate from '{field_name}'")
                self.settings_manager.delete(field_name)
                duplicates_removed.append((field_name, key_combo, first_field))
            else:

                seen_combos[normalized_combo] = field_name

        if duplicates_removed:
            print(f"Removed {len(duplicates_removed)} duplicate keybind(s)")
        else:
            print("No duplicate keybinds found")

    def _register_all_hotkeys(self):
        hotkey_macro_map = {
            'ceo_buzzard_key': 'ceo_buzzard_key',
            'spawn_mc_bike_key': 'spawn_mc_bike_key',
            'request_sparrow_key': 'request_sparrow_key',
            'return_sparrow_key': 'return_sparrow_key',
            'call_mechanic_key': 'call_mechanic_key',
            'mors_repair_all_key': 'mors_repair_all_key',
            'ghost_organization_key': 'ghost_organization_key',
            'lester_off_radar_key': 'lester_off_radar_key',
            'ceo_bribe_authorities_key': 'ceo_bribe_authorities_key',
            'cops_turn_blind_eye_key': 'cops_turn_blind_eye_key',
            'drop_bst_key': 'drop_bst_key',
            'remove_stars_key': 'remove_stars_key',
            'quit_and_rejoin_ceo_key': 'quit_and_rejoin_ceo_key',
            'reequip_outfit_key': 'reequip_outfit_key',
            'activate_thermal_key': 'activate_thermal_key',
            'vehicle_thermal_key': 'vehicle_thermal_key',
            'rebuy_ammo_key': 'rebuy_ammo_key',
            'open_snacks_key': 'open_snacks_key',
            'toggle_crosshair_key': 'toggle_crosshair_key',
            'ceo_outfit_toggle_key': 'ceo_outfit_toggle_key',
            'toggle_script_key': 'toggle_script_key',
            'custom_macro_1_key': 'custom_macro_1_key',
            'custom_macro_2_key': 'custom_macro_2_key',
            'custom_macro_3_key': 'custom_macro_3_key',
        }

        for setting_name, macro_name in hotkey_macro_map.items():
            hotkey_string = self.settings_manager.get(setting_name, "")
            if hotkey_string:

                if setting_name == 'toggle_crosshair_key':
                    callback = lambda c=self.ui.customizer: c.toggle_crosshair(enable=None)
                elif setting_name == 'toggle_script_key':
                    callback = lambda u=self.ui: u.togglebutton()
                else:

                    callback = lambda m=macro_name: self.macro_executor.execute(m)

                self.hotkey_manager.register_hotkey(setting_name, hotkey_string, callback)

    def _reregister_hotkey(self, setting_name):
        self.hotkey_manager.unregister_hotkey(setting_name)

        hotkey_string = self.settings_manager.get(setting_name, "")

        if not hotkey_string:
            print(f"Cleared hotkey: {setting_name}")
            return  

        hotkey_macro_map = {
            'ceo_buzzard_key': 'ceo_buzzard_key',
            'spawn_mc_bike_key': 'spawn_mc_bike_key',
            'request_sparrow_key': 'request_sparrow_key',
            'return_sparrow_key': 'return_sparrow_key',
            'call_mechanic_key': 'call_mechanic_key',
            'mors_repair_all_key': 'mors_repair_all_key',
            'ghost_organization_key': 'ghost_organization_key',
            'lester_off_radar_key': 'lester_off_radar_key',
            'ceo_bribe_authorities_key': 'ceo_bribe_authorities_key',
            'cops_turn_blind_eye_key': 'cops_turn_blind_eye_key',
            'drop_bst_key': 'drop_bst_key',
            'remove_stars_key': 'remove_stars_key',
            'quit_and_rejoin_ceo_key': 'quit_and_rejoin_ceo_key',
            'reequip_outfit_key': 'reequip_outfit_key',
            'activate_thermal_key': 'activate_thermal_key',
            'vehicle_thermal_key': 'vehicle_thermal_key',
            'rebuy_ammo_key': 'rebuy_ammo_key',
            'open_snacks_key': 'open_snacks_key',
            'toggle_crosshair_key': 'toggle_crosshair_key',
            'ceo_outfit_toggle_key': 'ceo_outfit_toggle_key',
            'toggle_script_key': 'toggle_script_key',
            'custom_macro_1_key': 'custom_macro_1_key',
            'custom_macro_2_key': 'custom_macro_2_key',
            'custom_macro_3_key': 'custom_macro_3_key',
        }

        macro_name = hotkey_macro_map.get(setting_name)
        if not macro_name:
            print(f"Unknown hotkey setting: {setting_name}")
            return

        if setting_name == 'toggle_crosshair_key':
            callback = lambda c=self.ui.customizer: c.toggle_crosshair(enable=None)
        elif setting_name == 'toggle_script_key':
            callback = lambda u=self.ui: u.togglebutton()
        else:
            callback = lambda m=macro_name: self.macro_executor.execute(m)

        self.hotkey_manager.register_hotkey(setting_name, hotkey_string, callback)
        print(f"Re-registered hotkey: {setting_name} = {hotkey_string}")

    def closeEvent(self, event):
        print("Closing GTA Utils...")

        if hasattr(self, 'stdout_redirector'):
            sys.stdout = self.stdout_redirector.original_stream
        if hasattr(self, 'stderr_redirector'):
            sys.stderr = self.stderr_redirector.original_stream

        self.hotkey_manager.stop()

        ProcessUtils.cleanup_firewall_rules()

        event.accept()
        print("Goodbye!")

def main():
    import threading
    from pathlib import Path

    try:
        if os.name == 'nt':  

            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                "cns.gtautils.v1.0"
            )
    except Exception as e:
        print(f"Warning: Could not set AppUserModelID: {e}")

    try:
        import urllib.request
        urllib.request.urlopen("https://conspiracy.moe/gtautils/index.php", timeout=2) # usage statistic because im nosy, remove this block if you like men
    except:
        pass

    def thread_exception_handler(args):
        print(f"CRITICAL ERROR: Thread '{args.thread.name}' crashed!")
        print(f"Exception: {args.exc_type.__name__}: {args.exc_value}")
        import traceback
        traceback.print_tb(args.exc_traceback)

    if hasattr(threading, 'excepthook'):
        threading.excepthook = thread_exception_handler

    app = QtWidgets.QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(True)

    try:
        icon_path = Path(__file__).parent / "appicon.ico"
        if icon_path.exists():
            app.setWindowIcon(QtGui.QIcon(str(icon_path)))
        else:

            if getattr(sys, 'frozen', False):
                icon_path = Path(sys._MEIPASS) / "appicon.ico"
                if icon_path.exists():
                    app.setWindowIcon(QtGui.QIcon(str(icon_path)))
    except Exception as e:
        print(f"Warning: Could not set app icon: {e}")

    main_window = MainWindow()
    main_window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()