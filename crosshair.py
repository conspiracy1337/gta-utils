import sys
import json
import pygame
import threading
from win32api import GetSystemMetrics
from win32con import *
from win32gui import *
from PyQt5.QtWidgets import QApplication, QDialog, QVBoxLayout, QPushButton, QColorDialog, QLineEdit, QFileDialog
from PyQt5.QtGui import QColor, QImage, QPixmap
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QRegExpValidator
from PyQt5.QtCore import QRegExp
import os
import time

APPDATA_PATH = os.path.join(os.getenv('APPDATA'), 'GTAUtils')
JSON_FILE_PATH = os.path.join(APPDATA_PATH, 'crosshair.json')

if not os.path.exists(APPDATA_PATH):
    os.makedirs(APPDATA_PATH)

DEFAULT_SETTINGS = {
    "custom_image": False,
    "image_path": "",
    "offset": [0, 0],
    "color": [255, 255, 255]
}

def load_settings():
    if os.path.exists(JSON_FILE_PATH):
        try:
            with open(JSON_FILE_PATH, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"Error loading crosshair settings: {e}. Using defaults.")
            return DEFAULT_SETTINGS
    else:
        return DEFAULT_SETTINGS

def save_settings(settings):
    with open(JSON_FILE_PATH, 'w') as f:
        json.dump(settings, f, indent=4)

def set_window_click_through(hwnd):
    extended_style = GetWindowLong(hwnd, GWL_EXSTYLE)
    SetWindowLong(hwnd, GWL_EXSTYLE, extended_style | WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_TOOLWINDOW)
    SetLayeredWindowAttributes(hwnd, 0, 0, LWA_COLORKEY)  

    SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE)

class CrosshairRenderer:
    def __init__(self):
        pygame.init()
        screen_width = GetSystemMetrics(0)
        screen_height = GetSystemMetrics(1)
        self.screen = pygame.display.set_mode((screen_width, screen_height), pygame.NOFRAME | pygame.SRCALPHA)

        self.preview_surface = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)

        self.settings = load_settings()

        hwnd = pygame.display.get_wm_info()['window']
        set_window_click_through(hwnd)  

        SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, screen_width, screen_height, 0)

        self.crosshair_color = tuple(self.settings['color'])
        self.crosshair_image = None if not self.settings['custom_image'] else pygame.image.load(self.settings['image_path']).convert_alpha()
        self.dot_radius = 2
        self.center_x = screen_width // 2
        self.center_y = screen_height // 2
        self.offset_x, self.offset_y = self.settings['offset']
        self.running = True
        self.crosshair_visible = False  

        self.preview_crosshair_visible = True  

        self._needs_redraw = True  

    def draw_crosshair(self):
        self.screen.fill((0, 0, 0, 0))  

        if self.crosshair_visible:
            if self.crosshair_image:
                image_rect = self.crosshair_image.get_rect(center=(self.center_x + self.offset_x, self.center_y + self.offset_y))
                self.screen.blit(self.crosshair_image, image_rect)
            else:
                pygame.draw.circle(self.screen, self.crosshair_color, (self.center_x + self.offset_x, self.center_y + self.offset_y), self.dot_radius)

        pygame.display.update()  

    def draw_preview_crosshair(self):
        self.preview_surface.fill((0, 0, 0, 0))  

        if self.crosshair_image:
            image_rect = self.crosshair_image.get_rect(center=(self.center_x + self.offset_x, self.center_y + self.offset_y))
            self.preview_surface.blit(self.crosshair_image, image_rect)
        else:
            pygame.draw.circle(self.preview_surface, self.crosshair_color, (self.center_x + self.offset_x, self.center_y + self.offset_y), self.dot_radius)

        pygame.display.update()

    def toggle_crosshair_visibility(self):
        self.crosshair_visible = not self.crosshair_visible
        self._needs_redraw = True  

    def update_crosshair_color(self, color):
        rgb = color.getRgb()[:3]  

        self.crosshair_color = rgb
        self.settings['color'] = rgb  

        save_settings(self.settings)
        self._needs_redraw = True  

    def upload_custom_image(self, file_path):
        self.crosshair_image = pygame.image.load(file_path).convert_alpha()
        self.settings['custom_image'] = True
        self.settings['image_path'] = file_path
        save_settings(self.settings)
        self._needs_redraw = True  

    def reset_to_dot(self):
        self.crosshair_image = None
        self.settings['custom_image'] = False
        self.settings['image_path'] = ""
        save_settings(self.settings)
        self._needs_redraw = True  

    def update_offset(self, x, y):
        self.offset_x, self.offset_y = x, y
        self.settings['offset'] = [x, y]
        save_settings(self.settings)
        self._needs_redraw = True  

    def run(self):
        try:
            while self.running:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self.running = False

                if self._needs_redraw:
                    self.draw_crosshair()
                    self._needs_redraw = False

                pygame.time.delay(100)  

        finally:
            pygame.quit()  

class CrosshairCustomizer:
    def __init__(self, crosshair_preview, color_button):
        self.settings = load_settings()
        self.renderer = CrosshairRenderer()
        self.overlay_thread = threading.Thread(target=self.renderer.run, daemon=True)
        self.overlay_thread.start()
        self.crosshair_preview = crosshair_preview
        self.color_button = color_button

        self._preview_qimage = None
        self._preview_pixmap = None
        self.update_crosshair_preview()
        self.color_button.setStyleSheet(f"background-color: rgb({self.settings['color'][0]}, {self.settings['color'][1]}, {self.settings['color'][2]})")

    def dot_button_click(self):
        self.renderer.reset_to_dot()
        self.update_crosshair_preview()

    def custom_button_click(self):

        file_name, _ = QFileDialog.getOpenFileName(None, "Select Crosshair Image", "", "Image Files (*.png)")
        if file_name:
            self.renderer.upload_custom_image(file_name)
            time.sleep(0.1)
            self.update_crosshair_preview()

    def windowed_button_click(self):
        self.renderer.update_offset(-1, 12)
        self.update_crosshair_preview()

    def borderless_button_click(self):
        self.renderer.update_offset(0, 0)
        self.update_crosshair_preview()

    def offset_button_click(self):
        offset_dialog = QDialog(None)  

        offset_dialog.setWindowTitle("Set Offset")
        offset_dialog.setWindowFlag(Qt.WindowContextHelpButtonHint, False)

        layout = QVBoxLayout()

        self.x_offset_input = QLineEdit()
        self.x_offset_input.setPlaceholderText("X Offset")
        self.y_offset_input = QLineEdit()
        self.y_offset_input.setPlaceholderText("Y Offset")
        int_validator = QRegExpValidator(QRegExp("^-?\\d*$"), self.x_offset_input)
        self.x_offset_input.setValidator(int_validator)
        self.y_offset_input.setValidator(int_validator)

        layout.addWidget(self.x_offset_input)
        layout.addWidget(self.y_offset_input)

        save_button = QPushButton("Save Offset")
        save_button.clicked.connect(lambda: self.save_offset(offset_dialog))  

        layout.addWidget(save_button)

        offset_dialog.setLayout(layout)
        offset_dialog.exec_()
        self.update_crosshair_preview()

    def save_offset(self, offset_dialog):
        x_offset = self.get_integer_input(self.x_offset_input.text())
        y_offset = self.get_integer_input(self.y_offset_input.text())
        self.renderer.update_offset(x_offset, y_offset)

        offset_dialog.accept()
        self.update_crosshair_preview()

    def get_integer_input(self, text):
        try:
            return int(text)
        except ValueError:
            return 0

    def color_button_click(self):
        color = QColorDialog.getColor(QColor(*self.renderer.crosshair_color), None)
        if color.isValid():
            self.renderer.update_crosshair_color(color)
            self.color_button.setStyleSheet(f"background-color: rgb({color.red()}, {color.green()}, {color.blue()})")
            self.update_crosshair_preview()

    def toggle_crosshair(self, enable: bool = None):
        if enable is None:

            self.renderer.toggle_crosshair_visibility()
            print(f"Crosshair {'enabled' if self.renderer.crosshair_visible else 'disabled'}")
        else:

            if enable and not self.renderer.crosshair_visible:
                self.renderer.toggle_crosshair_visibility()
                print("Crosshair enabled")
            elif not enable and self.renderer.crosshair_visible:
                self.renderer.toggle_crosshair_visibility()
                print("Crosshair disabled")

    def update_crosshair_preview(self):

        self.renderer.draw_preview_crosshair()  

        surface = self.renderer.preview_surface.copy()

        raw_data = pygame.image.tostring(surface, 'RGBA')

        width, height = surface.get_width(), surface.get_height()
        if self._preview_qimage is None or self._preview_qimage.size() != (width, height):
            self._preview_qimage = QImage(raw_data, width, height, QImage.Format_RGBA8888)
        else:

            self._preview_qimage = QImage(raw_data, width, height, QImage.Format_RGBA8888)

        self._preview_pixmap = QPixmap.fromImage(self._preview_qimage)

        self.crosshair_preview.setPixmap(self._preview_pixmap)

if __name__ == '__main__':
    app = QApplication(sys.argv)

    window = CrosshairCustomizer()
    app.exec_()