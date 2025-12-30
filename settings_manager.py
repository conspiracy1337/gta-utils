import json
import os
import threading
from threading import Timer


class SettingsManager:
    def __init__(self, app_name='GTAUtils'):
        self._appdata_folder = os.path.join(os.getenv('APPDATA'), 'cns', 'gta-utils')
        self._settings_file = os.path.join(self._appdata_folder, 'settings.json')
        self._lock = threading.Lock()
        self._settings = {}
        self._save_timer = None
        self._save_debounce_delay = 0.5  # seconds
        self._ensure_folder_exists()
        self._load()

    def _ensure_folder_exists(self):
        if not os.path.exists(self._appdata_folder):
            os.makedirs(self._appdata_folder)
            print(f"Created directory: {self._appdata_folder}")

    def _load(self):
        with self._lock:
            if os.path.exists(self._settings_file):
                try:
                    with open(self._settings_file, 'r') as f:
                        self._settings = json.load(f)
                    print(f"Settings loaded from {self._settings_file}")
                except json.JSONDecodeError:
                    print("Invalid JSON detected. Using empty settings.")
                    self._settings = {}
            else:
                print("Settings file not found. Using empty settings.")
                self._settings = {}

    def load(self):
        self._load()
        with self._lock:
            return self._settings.copy()

    def save(self, settings=None, immediate=False):
        if immediate:
            self._save_immediate(settings)
        else:
            if self._save_timer is not None:
                self._save_timer.cancel()

            self._save_timer = Timer(self._save_debounce_delay, lambda: self._save_immediate(settings))
            self._save_timer.start()

    def _save_immediate(self, settings=None):
        try:
            with self._lock:
                if settings is not None:
                    self._settings = settings

                with open(self._settings_file, 'w', encoding='utf-8') as f:
                    json.dump(self._settings, f, indent=4)
            print(f"Settings saved successfully")
        except IOError as e:
            print(f"ERROR: Failed to save settings: {e}")
        except Exception as e:
            print(f"ERROR: Unexpected error saving settings: {e}")

    def get(self, key, default=None):
        with self._lock:
            return self._settings.get(key, default)

    def set(self, key, value, immediate=False):
        with self._lock:
            self._settings[key] = value
        self.save(immediate=immediate)

    def delete(self, key, immediate=False):
        with self._lock:
            if key in self._settings:
                del self._settings[key]
        self.save(immediate=immediate)

    def get_all(self):
        with self._lock:
            return self._settings.copy()

    def update(self, new_settings):
        with self._lock:
            self._settings.update(new_settings)
        self.save()

    def get_appdata_folder(self):
        return self._appdata_folder