import threading
import time
from pynput import keyboard as pynput_keyboard

class HotkeyManager:
    VK_MAPPINGS = {

        '0': 0x30, '1': 0x31, '2': 0x32, '3': 0x33, '4': 0x34,
        '5': 0x35, '6': 0x36, '7': 0x37, '8': 0x38, '9': 0x39,

        'NUM0': 0x60, 'NUM1': 0x61, 'NUM2': 0x62, 'NUM3': 0x63, 'NUM4': 0x64,
        'NUM5': 0x65, 'NUM6': 0x66, 'NUM7': 0x67, 'NUM8': 0x68, 'NUM9': 0x69,
        'NUMMULTIPLY': 0x6A, 'NUMPLUS': 0x6B, 'NUMMINUS': 0x6D,
        'NUMDECIMAL': 0x6E, 'NUMDIVIDE': 0x6F,

        'A': 0x41, 'B': 0x42, 'C': 0x43, 'D': 0x44, 'E': 0x45, 'F': 0x46,
        'G': 0x47, 'H': 0x48, 'I': 0x49, 'J': 0x4A, 'K': 0x4B, 'L': 0x4C,
        'M': 0x4D, 'N': 0x4E, 'O': 0x4F, 'P': 0x50, 'Q': 0x51, 'R': 0x52,
        'S': 0x53, 'T': 0x54, 'U': 0x55, 'V': 0x56, 'W': 0x57, 'X': 0x58,
        'Y': 0x59, 'Z': 0x5A,

        'F1': 0x70, 'F2': 0x71, 'F3': 0x72, 'F4': 0x73, 'F5': 0x74,
        'F6': 0x75, 'F7': 0x76, 'F8': 0x77, 'F9': 0x78, 'F10': 0x79,
        'F11': 0x7A, 'F12': 0x7B,
        'F13': 0x7C, 'F14': 0x7D, 'F15': 0x7E, 'F16': 0x7F, 'F17': 0x80,
        'F18': 0x81, 'F19': 0x82, 'F20': 0x83, 'F21': 0x84, 'F22': 0x85,
        'F23': 0x86, 'F24': 0x87,

        'SHIFT': 0x10, 'CTRL': 0x11, 'ALT': 0x12, 'CONTROL': 0x11,
        'LSHIFT': 0xA0, 'RSHIFT': 0xA1,
        'LCTRL': 0xA2, 'RCTRL': 0xA3,
        'LALT': 0xA4, 'RALT': 0xA5,

        'LEFT': 0x25, 'UP': 0x26, 'RIGHT': 0x27, 'DOWN': 0x28,

        'SPACE': 0x20, 'ENTER': 0x0D, 'ESC': 0x1B, 'TAB': 0x09,
        'BACKSPACE': 0x08, 'DELETE': 0x2E, 'INSERT': 0x2D,
        'HOME': 0x24, 'END': 0x23, 'PGUP': 0x21, 'PGDN': 0x22,
        'PAGEUP': 0x21, 'PAGEDOWN': 0x22,  

        'MINUS': 0xBD, 'EQUALS': 0xBB, 'LBRACKET': 0xDB, 'RBRACKET': 0xDD,
        'SEMICOLON': 0xBA, 'APOSTROPHE': 0xDE, 'COMMA': 0xBC, 'PERIOD': 0xBE,
        'SLASH': 0xBF, 'BACKSLASH': 0xDC, 'GRAVE': 0xC0,
    }

    VK_TO_NAME = {vk: name for name, vk in VK_MAPPINGS.items()}

    MODIFIER_VKS = {0x10, 0x11, 0x12, 0xA0, 0xA1, 0xA2, 0xA3, 0xA4, 0xA5}

    GENERIC_MODIFIER_VKS = {
        0x10,  

        0x11,  

        0x12,  

    }

    DEBOUNCE_TIME = 0.2

    def __init__(self):
        self._hotkeys = {}  

        self._hotkey_index = {}  

        self._pressed_keys = set()  

        self._pressed_modifiers = set()  

        self._last_trigger_time = {}
        self._running = False
        self._lock = threading.Lock()
        self._listener = None  

        self._health_timer = None  

        self._macro_executor_ref = None  

    def set_macro_executor_reference(self, macro_executor):
        self._macro_executor_ref = macro_executor

    def _check_listener_health(self):
        try:
            if not self._running:
                return

            if self._listener and not self._listener.running:
                print("WARNING: Keyboard listener stopped. Restarting...")
                self._restart_listener()
        except Exception as e:
            print(f"ERROR in health check: {e}")

            try:
                self._restart_listener()
            except Exception as restart_error:
                print(f"CRITICAL: Failed to restart listener: {restart_error}")

    def _restart_listener(self):
        try:

            if self._listener:
                try:
                    self._listener.stop()
                except:
                    pass
                self._listener = None

            import time
            time.sleep(0.5)

            from pynput import keyboard as pynput_keyboard
            self._listener = pynput_keyboard.Listener(
                on_press=self._on_key_press_pynput,
                on_release=self._on_key_release_pynput
            )
            self._listener.daemon = True
            self._listener.start()

            print("Listener restarted successfully")
        except Exception as e:
            print(f"ERROR restarting listener: {e}")

    def _start_health_watchdog(self):
        import threading

        def check_and_restart():
            if not self._running:
                return  

            self._check_listener_health()

            self._health_timer = threading.Timer(5.0, check_and_restart)
            self._health_timer.daemon = True
            self._health_timer.start()

        self._health_timer = threading.Timer(5.0, check_and_restart)
        self._health_timer.daemon = True
        self._health_timer.start()

    def register_hotkey(self, name, hotkey_string, callback):
        if not hotkey_string or not callback:
            return False

        modifiers_vk, key_vk = self._parse_hotkey(hotkey_string)

        if key_vk is None:
            print(f"Warning: Could not parse key from '{hotkey_string}'")
            return False

        with self._lock:
            self._hotkeys[name] = {
                'modifiers_vk': modifiers_vk,
                'key_vk': key_vk,
                'callback': callback,
                'original_string': hotkey_string
            }

            if key_vk not in self._hotkey_index:
                self._hotkey_index[key_vk] = set()
            self._hotkey_index[key_vk].add(name)

        print(f"Registered hotkey: {name} = {hotkey_string} (mod VKs: {modifiers_vk}, key VK: 0x{key_vk:02X})")
        return True

    def unregister_hotkey(self, name):
        with self._lock:
            if name in self._hotkeys:

                key_vk = self._hotkeys[name]['key_vk']
                if key_vk in self._hotkey_index:
                    self._hotkey_index[key_vk].discard(name)
                    if not self._hotkey_index[key_vk]:
                        del self._hotkey_index[key_vk]

                del self._hotkeys[name]
                if name in self._last_trigger_time:
                    del self._last_trigger_time[name]
                return True
        return False

    def clear_all_hotkeys(self):
        with self._lock:
            self._hotkeys.clear()
            self._hotkey_index.clear()
            self._last_trigger_time.clear()

    def start(self):
        if self._running:
            print("HotkeyManager is already running.")
            return False

        if self._listener is not None:
            try:
                self._listener.stop()
                self._listener = None
            except:
                pass

        self._running = True

        self._listener = pynput_keyboard.Listener(
            on_press=self._on_key_press_pynput,
            on_release=self._on_key_release_pynput
        )
        self._listener.start()

        self._start_health_watchdog()
        print("HotkeyManager started with health monitoring (pynput).")

        return True

    def stop(self):
        if not self._running:
            return False

        self._running = False

        if self._listener:
            self._listener.stop()
            self._listener = None

        if hasattr(self, '_health_timer') and self._health_timer:
            try:
                self._health_timer.cancel()
                self._health_timer = None
            except:
                pass

        self._pressed_keys.clear()
        self._pressed_modifiers.clear()

        print("HotkeyManager stopped.")
        return True

    def _parse_hotkey(self, hotkey_string):
        parts = [part.strip().upper() for part in hotkey_string.split('+')]

        modifiers_vk = set()
        key_vk = None

        for part in parts:

            if part in ['CONTROL', 'LCTRL', 'RCTRL']:
                part = 'CTRL'
            elif part in ['LSHIFT', 'RSHIFT']:
                part = 'SHIFT'
            elif part in ['LALT', 'RALT']:
                part = 'ALT'

            vk = self.VK_MAPPINGS.get(part)

            if vk is None:
                print(f"Warning: Unknown key '{part}' in hotkey '{hotkey_string}'")
                continue

            if vk == 0xA0 or vk == 0xA1:  # LSHIFT/RSHIFT
                vk = 0x10  

            elif vk == 0xA2 or vk == 0xA3:  # LCTRL/RCTRL
                vk = 0x11  

            elif vk == 0xA4 or vk == 0xA5:  # LALT/RALT
                vk = 0x12  

            if vk in self.GENERIC_MODIFIER_VKS:
                modifiers_vk.add(vk)
            else:
                if key_vk is not None:
                    print(f"Warning: Multiple non-modifier keys in '{hotkey_string}'. Using last: {part}")
                key_vk = vk

        return modifiers_vk, key_vk

    def _on_key_press_pynput(self, key):
        if not self._running:
            return

        try:

            vk = self._pynput_key_to_vk(key)
            if vk is None:
                return

            normalized_vk = vk
            if vk == 0xA0 or vk == 0xA1:  # LSHIFT/RSHIFT
                normalized_vk = 0x10
            elif vk == 0xA2 or vk == 0xA3:  # LCTRL/RCTRL
                normalized_vk = 0x11
            elif vk == 0xA4 or vk == 0xA5:  # LALT/RALT
                normalized_vk = 0x12

            if normalized_vk in self.GENERIC_MODIFIER_VKS:
                self._pressed_modifiers.add(normalized_vk)

            is_new_press = vk not in self._pressed_keys
            self._pressed_keys.add(vk)

            if is_new_press:
                self._check_hotkey_match(normalized_vk)

        except Exception as e:
            print(f"Error in key press handler: {e}")

    def _on_key_release_pynput(self, key):
        if not self._running:
            return

        try:
            vk = self._pynput_key_to_vk(key)
            if vk is None:
                return

            normalized_vk = vk
            if vk == 0xA0 or vk == 0xA1:
                normalized_vk = 0x10
            elif vk == 0xA2 or vk == 0xA3:
                normalized_vk = 0x11
            elif vk == 0xA4 or vk == 0xA5:
                normalized_vk = 0x12

            self._pressed_keys.discard(vk)
            if normalized_vk in self.GENERIC_MODIFIER_VKS:
                self._pressed_modifiers.discard(normalized_vk)

            for hotkey_name in ['custom_macro_1_key', 'custom_macro_2_key', 'custom_macro_3_key']:
                if hotkey_name in self._hotkeys:
                    info = self._hotkeys[hotkey_name]
                    if info['key_vk'] == vk and not self._pressed_modifiers:
                        slot_name = hotkey_name.replace('_key', '')
                        if self._macro_executor_ref:

                            settings = getattr(self._macro_executor_ref, '_settings', None)
                            if settings:
                                macro_data = settings.get(slot_name, {})
                                if macro_data.get('activation_mode') == 'hold':
                                    self._macro_executor_ref.stop_hold_mode(slot_name)

        except Exception as e:
            print(f"Error in key release handler: {e}")

    def _pynput_key_to_vk(self, key):
        from pynput.keyboard import Key, KeyCode

        if isinstance(key, KeyCode):
            if hasattr(key, 'vk') and key.vk is not None:
                return key.vk

            if hasattr(key, 'char') and key.char:
                char = key.char.upper()
                if char in self.VK_MAPPINGS:
                    return self.VK_MAPPINGS[char]

        elif isinstance(key, Key):
            key_name_map = {
                Key.shift: 0x10, Key.shift_l: 0xA0, Key.shift_r: 0xA1,
                Key.ctrl: 0x11, Key.ctrl_l: 0xA2, Key.ctrl_r: 0xA3,
                Key.alt: 0x12, Key.alt_l: 0xA4, Key.alt_r: 0xA5,
                Key.f1: 0x70, Key.f2: 0x71, Key.f3: 0x72, Key.f4: 0x73,
                Key.f5: 0x74, Key.f6: 0x75, Key.f7: 0x76, Key.f8: 0x77,
                Key.f9: 0x78, Key.f10: 0x79, Key.f11: 0x7A, Key.f12: 0x7B,
                Key.f13: 0x7C, Key.f14: 0x7D, Key.f15: 0x7E, Key.f16: 0x7F,
                Key.f17: 0x80, Key.f18: 0x81, Key.f19: 0x82, Key.f20: 0x83,
                Key.f21: 0x84, Key.f22: 0x85, Key.f23: 0x86, Key.f24: 0x87,
                Key.left: 0x25, Key.up: 0x26, Key.right: 0x27, Key.down: 0x28,
                Key.home: 0x24, Key.end: 0x23, Key.page_up: 0x21, Key.page_down: 0x22,
                Key.insert: 0x2D, Key.delete: 0x2E,
                Key.space: 0x20, Key.enter: 0x0D, Key.esc: 0x1B, Key.tab: 0x09,
                Key.backspace: 0x08,
            }
            return key_name_map.get(key)

        return None

    def _check_hotkey_match(self, pressed_vk):
        with self._lock:
            candidate_names = self._hotkey_index.get(pressed_vk, set()).copy()
            if not candidate_names:
                return  

            candidates = {name: self._hotkeys[name] for name in candidate_names if name in self._hotkeys}
            pressed_modifiers_copy = self._pressed_modifiers.copy()

        for name, hotkey_info in candidates.items():
            required_modifiers_vk = hotkey_info['modifiers_vk']
            required_key_vk = hotkey_info['key_vk']

            if required_modifiers_vk != pressed_modifiers_copy:
                continue

            if required_key_vk != pressed_vk:
                continue

            with self._lock:
                pressed_keys_snapshot = self._pressed_keys.copy()

            non_modifier_pressed = [vk for vk in pressed_keys_snapshot
                                   if vk not in self.MODIFIER_VKS]

            if len(non_modifier_pressed) != 1 or non_modifier_pressed[0] != required_key_vk:
                continue  

            if self._should_trigger(name):
                self._trigger_hotkey(name, hotkey_info['callback'])
                break  

    def _should_trigger(self, name):
        current_time = time.time()

        with self._lock:
            last_time = self._last_trigger_time.get(name, 0)

            if current_time - last_time < self.DEBOUNCE_TIME:
                return False

            self._last_trigger_time[name] = current_time
            return True

    def _trigger_hotkey(self, name, callback):
        print(f"Hotkey triggered: {name}")

        thread = threading.Thread(target=callback, daemon=True)
        thread.start()

    def get_registered_hotkeys(self):
        with self._lock:
            return {
                name: info['original_string']
                for name, info in self._hotkeys.items()
            }

    def get_current_modifiers(self):
        return self._pressed_modifiers.copy()

