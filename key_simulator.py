import time
import random
from pynput.keyboard import Controller, Key, KeyCode
import pyautogui
from constants import GLOBAL_DELAY
import ctypes

class KeySimulator:
    def __init__(self, delay_range=(GLOBAL_DELAY, GLOBAL_DELAY)):
        self._delay_range = delay_range
        self._controller = Controller()

        self._key_mapping = {
            "UP": Key.up,
            "DOWN": Key.down,
            "LEFT": Key.left,
            "RIGHT": Key.right,
            "ENTER": Key.enter,
            "ESC": Key.esc,
            "BACKSPACE": Key.backspace,
            "SPACE": Key.space,
            "SHIFT": Key.shift,
            "LSHIFT": Key.shift_l,
            "RSHIFT": Key.shift_r,
            "CTRL": Key.ctrl,
            "LCTRL": Key.ctrl_l,
            "RCTRL": Key.ctrl_r,
            "ALT": Key.alt,
            "LALT": Key.alt_l,
            "RALT": Key.alt_r,
            "TAB": Key.tab,
            "F1": Key.f1,
            "F2": Key.f2,
            "F3": Key.f3,
            "F4": Key.f4,
            "F5": Key.f5,
            "F6": Key.f6,
            "F7": Key.f7,
            "F8": Key.f8,
            "F9": Key.f9,
            "F10": Key.f10,
            "F11": Key.f11,
            "F12": Key.f12,
            "HOME": Key.home,
            "END": Key.end,
            "PGUP": Key.page_up,
            "PGDN": Key.page_down,
            "PAGEUP": Key.page_up,
            "PAGEDOWN": Key.page_down,
            "INSERT": Key.insert,
            "DELETE": Key.delete,

            "NUM0": 0x60,
            "NUM1": 0x61,
            "NUM2": 0x62,
            "NUM3": 0x63,
            "NUM4": 0x64,
            "NUM5": 0x65,
            "NUM6": 0x66,
            "NUM7": 0x67,
            "NUM8": 0x68,
            "NUM9": 0x69,
            "NUMMULTIPLY": 0x6A,
            "NUMPLUS": 0x6B,
            "NUMMINUS": 0x6D,
            "NUMDECIMAL": 0x6E,
            "NUMDIVIDE": 0x6F,
        }

    def press(self, key, delay_range=None):
        if key.upper() == "SCROLL_UP":
            self.scroll('up')
            return
        elif key.upper() == "SCROLL_DOWN":
            self.scroll('down')
            return

        pynput_key = self._get_pynput_key(key)

        delay = delay_range if delay_range else self._delay_range

        self._controller.press(pynput_key)
        time.sleep(random.uniform(delay[0] / 1000, delay[1] / 1000))
        self._controller.release(pynput_key)

    def _get_pynput_key(self, key_name):
        key_upper = key_name.upper()

        if key_upper in self._key_mapping:
            mapped_value = self._key_mapping[key_upper]

            if isinstance(mapped_value, int):
                try:
                    return KeyCode.from_vk(mapped_value)
                except Exception as e:
                    print(f"ERROR: Invalid VK code {mapped_value} for key {key_name}: {e}")
                    return None

            return mapped_value

        if len(key_name) == 1:
            return key_name.lower()

        return key_name.lower()

    def release_all_keys(self):
        vk_to_key_map = {
            0x10: Key.shift,      

            0x11: Key.ctrl,       

            0x12: Key.alt,        

            0xA0: Key.shift_l,    

            0xA1: Key.shift_r,    

            0xA2: Key.ctrl_l,     

            0xA3: Key.ctrl_r,     

            0xA4: Key.alt_l,      

            0xA5: Key.alt_r,      

            0x5B: Key.cmd,        

            0x5C: Key.cmd_r,      

        }

        released_keys = []
        for vk, pynput_key in vk_to_key_map.items():
            try:

                if ctypes.windll.user32.GetAsyncKeyState(vk) & 0x8000:
                    self._controller.release(pynput_key)
                    released_keys.append(str(pynput_key))
            except Exception as e:

                pass

        if released_keys:
            print(f"Released modifier keys before macro: {', '.join(released_keys)}")

    def press_sequence(self, keys, delay_between=None):
        for key in keys:
            self.press(key)
            if delay_between:
                time.sleep(delay_between)

    def scroll(self, direction, amount=300):
        scroll_amount = amount if direction.lower() == 'up' else -amount
        pyautogui.scroll(scroll_amount)

    def hold_key(self, key, duration):
        pynput_key = self._get_pynput_key(key)
        self._controller.press(pynput_key)
        time.sleep(duration)
        self._controller.release(pynput_key)

    def press_combination(self, *keys):
        pynput_keys = [self._get_pynput_key(k) for k in keys]

        for key in pynput_keys:
            self._controller.press(key)

        time.sleep(0.05)

        for key in reversed(pynput_keys):
            self._controller.release(key)

