from PyQt5.QtCore import Qt

class UIController:
    def __init__(self, ui, settings_manager, hotkey_manager):
        self._ui = ui
        self._settings = settings_manager
        self._hotkey_manager = hotkey_manager
        self._pressed_keys = set()
        self._pressed_modifiers = set()
        self._letter_key = None  

        self._validating = False  

        self._reregister_callback = None  

        self._cheatsheet_update_callback = None  

        self._init_hotkey_field_list()
        self._setup_field_listeners()

    def _setup_field_listeners(self):
        fields = [
            'select_unarmed_key', 'phone_key', 'lester_up_count_value',
            'mors_up_count_value', 'mechanic_up_count_value',
            'ceo_buzzard_key', 'spawn_mc_bike_key', 'request_sparrow_key',
            'return_sparrow_key', 'call_mechanic_key', 'mors_repair_all_key',
            'ghost_organization_key', 'lester_off_radar_key', 'ceo_bribe_authorities_key',
            'cops_turn_blind_eye_key', 'drop_bst_key', 'remove_stars_key',
            'quit_and_rejoin_ceo_key', 'reequip_outfit_key', 'activate_thermal_key',
            'vehicle_thermal_key', 'rebuy_ammo_key', 'open_snacks_key',
            'toggle_crosshair_key'
        ]

        for field_name in fields:
            field = getattr(self._ui, field_name, None)
            if field:

                field.setContextMenuPolicy(Qt.NoContextMenu)

                field.keyPressEvent = self._create_key_press_handler(field)
                field.keyReleaseEvent = self._create_key_release_handler(field)
                field.textChanged.connect(self._create_text_change_handler(field))

                if hasattr(field, 'set_custom_focus_in_handler'):
                    field.set_custom_focus_in_handler(self._create_focus_in_handler(field))
                    field.set_custom_focus_out_handler(self._create_focus_out_handler(field))
                else:

                    field.focusInEvent = self._create_focus_in_handler(field)
                    field.focusOutEvent = self._create_focus_out_handler(field)

                setting_value = self._settings.get(field_name, "")
                field.setText(setting_value)

    def register_macros_tab_fields(self, macros_tab_fields):
        if macros_tab_fields:
            for field_name, field in macros_tab_fields.items():

                field.setContextMenuPolicy(Qt.NoContextMenu)

                field.keyPressEvent = self._create_key_press_handler(field)
                field.keyReleaseEvent = self._create_key_release_handler(field)
                field.textChanged.connect(self._create_text_change_handler(field))

                if hasattr(field, 'set_custom_focus_in_handler'):
                    field.set_custom_focus_in_handler(self._create_focus_in_handler(field))
                    field.set_custom_focus_out_handler(self._create_focus_out_handler(field))
                else:
                    field.focusInEvent = self._create_focus_in_handler(field)
                    field.focusOutEvent = self._create_focus_out_handler(field)

            print(f"Registered {len(macros_tab_fields)} Macros tab fields with UIController")

    def register_field(self, field):
        if field:

            if hasattr(field, 'set_custom_focus_in_handler'):
                field.set_custom_focus_in_handler(self._create_simple_focus_in_handler())
                field.set_custom_focus_out_handler(self._create_simple_focus_out_handler())
            else:

                original_focus_in = field.focusInEvent
                original_focus_out = field.focusOutEvent

                field.focusInEvent = lambda event: self._simple_focus_in(event, field, original_focus_in)
                field.focusOutEvent = lambda event: self._simple_focus_out(event, field, original_focus_out)

    def _create_simple_focus_in_handler(self):
        def handler(_event):

            if self._hotkey_manager and self._hotkey_manager._running:
                self._hotkey_manager.stop()
                print("Hotkey detection PAUSED (recorder field)")
        return handler

    def _create_simple_focus_out_handler(self):
        def handler(_event):

            if self._hotkey_manager and not self._hotkey_manager._running:
                self._hotkey_manager.start()
                print("Hotkey detection RESUMED (recorder field)")
        return handler

    def _simple_focus_in(self, event, _field, original_handler):
        if self._hotkey_manager and self._hotkey_manager._running:
            self._hotkey_manager.stop()
            print("Hotkey detection PAUSED (recorder field)")
        if original_handler:
            original_handler(event)

    def _simple_focus_out(self, event, _field, original_handler):
        if self._hotkey_manager and not self._hotkey_manager._running:
            self._hotkey_manager.start()
            print("Hotkey detection RESUMED (recorder field)")
        if original_handler:
            original_handler(event)

    def _create_key_press_handler(self, field):
        def handler(event):
            key = event.key()
            field_name = field.objectName()

            if key in (Qt.Key_Escape, Qt.Key_Return, Qt.Key_Enter):

                if self._validate_and_finalize_hotkey(field, allow_empty=True):
                    field.clearFocus()

                event.accept()  

                return

            if key in (Qt.Key_Delete, Qt.Key_Backspace):
                field.setText("Not Set")
                self._pressed_keys.clear()
                self._pressed_modifiers.clear()
                self._letter_key = None

                self._validate_and_finalize_hotkey(field, allow_empty=True)

                field.clearFocus()
                event.accept()  

                return

            is_numpad = bool(event.modifiers() & Qt.KeypadModifier)

            key_text = self._format_key(key, is_numpad)

            if not key_text:
                event.accept()  

                return

            if field_name == "phone_key":
                self._handle_phone_key_field(field, key_text)
            elif field_name in ["lester_up_count_value", "mors_up_count_value", "mechanic_up_count_value"]:
                self._handle_count_field(field, key_text)
            else:
                self._handle_hotkey_field(field, key_text)

            event.accept()

        return handler

    def _create_key_release_handler(self, field):
        def handler(event):
            key_text = self._format_key(event.key())

            if key_text in self._pressed_keys:
                self._pressed_keys.remove(key_text)

            if key_text in self._pressed_modifiers:
                self._pressed_modifiers.remove(key_text)

            if key_text == self._letter_key:
                self._letter_key = None

        return handler

    def _create_text_change_handler(self, field):
        def handler():

            pass

        return handler

    def _create_focus_in_handler(self, field):
        def handler(event):

            self._pressed_keys.clear()
            self._pressed_modifiers.clear()
            self._letter_key = None

            if self._hotkey_manager and self._hotkey_manager._running:
                self._hotkey_manager.stop()
                print("Hotkey detection PAUSED")

            from PyQt5 import QtWidgets
            QtWidgets.QLineEdit.focusInEvent(field, event)

        return handler

    def _create_focus_out_handler(self, field):
        def handler(event):

            self._validate_and_finalize_hotkey(field, allow_empty=True)

            if self._hotkey_manager and not self._hotkey_manager._running:
                self._hotkey_manager.start()
                print("Hotkey detection RESUMED")

            self._pressed_keys.clear()
            self._pressed_modifiers.clear()
            self._letter_key = None

            from PyQt5 import QtWidgets
            QtWidgets.QLineEdit.focusOutEvent(field, event)

        return handler

    def _validate_and_finalize_hotkey(self, field, allow_empty=True):
        if self._validating:
            return True

        self._validating = True
        try:
            field_name = field.objectName()
            value = field.text().strip()

            if value == "Not Set":
                value = ""

            if not value:
                if allow_empty:

                    self._settings.delete(field_name)
                    if field_name in self._hotkey_fields and self._reregister_callback:
                        self._reregister_callback(field_name)
                    if field_name in self._hotkey_fields and self._cheatsheet_update_callback:
                        self._cheatsheet_update_callback()
                    return True
                else:
                    return False

            if field_name in self._all_key_fields:
                has_conflict, conflict_msg, conflicting_field = self._check_hotkey_conflict(field_name, value)

                if has_conflict:

                    from PyQt5.QtWidgets import QMessageBox
                    reply = QMessageBox.question(
                        None,
                        "Hotkey Conflict",
                        f"{conflict_msg}\n\n"
                        f"Do you want to remove this keybind from '{self._get_field_label(conflicting_field)}' "
                        f"and use it for '{self._get_field_label(field_name)}' instead?",
                        QMessageBox.Yes | QMessageBox.No,
                        QMessageBox.No  

                    )

                    if reply == QMessageBox.Yes:

                        old_field = getattr(self._ui, conflicting_field, None)
                        if old_field:
                            old_field.setText("Not Set")

                        if hasattr(self._ui, '_macros_tab_fields') and conflicting_field in self._ui._macros_tab_fields:
                            self._ui._macros_tab_fields[conflicting_field].setText("Not Set")

                        self._settings.delete(conflicting_field)
                        if self._reregister_callback:
                            self._reregister_callback(conflicting_field)

                        if self._cheatsheet_update_callback:
                            self._cheatsheet_update_callback()

                    else:

                        field.setText("Not Set")
                        self._pressed_keys.clear()
                        self._pressed_modifiers.clear()
                        self._letter_key = None
                        return False

            self._settings.set(field_name, value)

            if field_name in self._hotkey_fields and self._reregister_callback:
                self._reregister_callback(field_name)

            if field_name in self._hotkey_fields and self._cheatsheet_update_callback:
                self._cheatsheet_update_callback()

            return True

        finally:

            self._validating = False

    def _handle_phone_key_field(self, field, key_text):
        if len(key_text) <= 5 and not key_text.isdigit():
            field.setText(key_text)

    def _handle_count_field(self, field, key_text):
        current_text = field.text()

        if not key_text:
            field.setText("")
            return

        if key_text.isdigit():
            new_value_str = current_text + key_text
            try:
                new_value = int(new_value_str)
                if 0 <= new_value <= 32:
                    field.setText(str(new_value))
            except ValueError:
                pass

    def _handle_hotkey_field(self, field, key_text):
        is_modifier = key_text in ['CTRL', 'SHIFT', 'ALT']

        if key_text in self._pressed_keys or key_text in self._pressed_modifiers:
            return

        if is_modifier:
            self._pressed_modifiers.add(key_text)
        else:

            if len(key_text) == 1 and key_text.isalnum():
                if self._letter_key:
                    self._pressed_keys.remove(self._letter_key)
                self._letter_key = key_text

            self._pressed_keys.add(key_text)

        self._update_field_with_combination(field)

    def _update_field_with_combination(self, field):
        sorted_keys = self._sort_keys(self._pressed_modifiers | self._pressed_keys)
        key_combination = " + ".join(sorted_keys)
        field.setText(key_combination)

    def _sort_keys(self, keys):
        ctrl_keys = [k for k in keys if "CTRL" in k]
        shift_keys = [k for k in keys if "SHIFT" in k]
        alt_keys = [k for k in keys if "ALT" in k]
        special_keys = [k for k in keys if k not in ctrl_keys + shift_keys + alt_keys and len(k) > 1]
        letter_keys = [k for k in keys if len(k) == 1 and k.isalpha()]
        number_keys = [k for k in keys if k.isdigit()]

        return ctrl_keys + shift_keys + alt_keys + special_keys + letter_keys + number_keys

    def _format_key(self, key_code, is_numpad=False):
        if is_numpad and Qt.Key_0 <= key_code <= Qt.Key_9:
            num = key_code - Qt.Key_0  

            return f"NUM{num}"

        if is_numpad:
            numpad_ops = {
                Qt.Key_Plus: "NUMPLUS",
                Qt.Key_Minus: "NUMMINUS",
                Qt.Key_Asterisk: "NUMMULTIPLY",
                Qt.Key_Slash: "NUMDIVIDE",
                Qt.Key_Period: "NUMDECIMAL",
                Qt.Key_Enter: "NUMENTER",
            }
            if key_code in numpad_ops:
                return numpad_ops[key_code]

        special_key = self._format_special_key(key_code)
        if special_key:
            return special_key

        if Qt.Key_0 <= key_code <= Qt.Key_9:
            return chr(key_code)

        if Qt.Key_A <= key_code <= Qt.Key_Z:
            return chr(key_code)

        if key_code in (Qt.Key_Backspace, Qt.Key_Space):
            return ""

        return ""

    def _format_special_key(self, key_code):
        special_keys = {
            Qt.Key_F1: "F1", Qt.Key_F2: "F2", Qt.Key_F3: "F3", Qt.Key_F4: "F4",
            Qt.Key_F5: "F5", Qt.Key_F6: "F6", Qt.Key_F7: "F7", Qt.Key_F8: "F8",
            Qt.Key_F9: "F9", Qt.Key_F10: "F10", Qt.Key_F11: "F11", Qt.Key_F12: "F12",
            Qt.Key_F13: "F13", Qt.Key_F14: "F14", Qt.Key_F15: "F15", Qt.Key_F16: "F16",
            Qt.Key_F17: "F17", Qt.Key_F18: "F18", Qt.Key_F19: "F19", Qt.Key_F20: "F20",
            Qt.Key_F21: "F21", Qt.Key_F22: "F22", Qt.Key_F23: "F23", Qt.Key_F24: "F24",
            Qt.Key_Left: "LEFT", Qt.Key_Right: "RIGHT",
            Qt.Key_Up: "UP", Qt.Key_Down: "DOWN",
            Qt.Key_Home: "HOME", Qt.Key_End: "END",
            Qt.Key_PageUp: "PGUP", Qt.Key_PageDown: "PGDN",
            Qt.Key_Insert: "INSERT", Qt.Key_Delete: "DEL",
            Qt.Key_Shift: "SHIFT", Qt.Key_Control: "CTRL", Qt.Key_Alt: "ALT",
        }

        return special_keys.get(key_code, None)

    def _init_hotkey_field_list(self):
        self._hotkey_fields = [
            'ceo_buzzard_key',
            'spawn_mc_bike_key',
            'request_sparrow_key',
            'return_sparrow_key',
            'call_mechanic_key',
            'mors_repair_all_key',
            'ghost_organization_key',
            'lester_off_radar_key',
            'ceo_bribe_authorities_key',
            'cops_turn_blind_eye_key',
            'drop_bst_key',
            'remove_stars_key',
            'quit_and_rejoin_ceo_key',
            'reequip_outfit_key',
            'activate_thermal_key',
            'vehicle_thermal_key',
            'rebuy_ammo_key',
            'open_snacks_key',
            'toggle_crosshair_key',
            'select_unarmed_key',
            'custom_macro_1_key',
            'custom_macro_2_key',
            'custom_macro_3_key',
        ]

        self._all_key_fields = self._hotkey_fields + ['phone_key']

    def set_reregister_callback(self, callback):
        self._reregister_callback = callback

    def set_cheatsheet_update_callback(self, callback):
        self._cheatsheet_update_callback = callback

    def _check_hotkey_conflict(self, field_name, hotkey_string):
        if not hotkey_string:
            return False, None, None

        new_keys = set(p.strip().upper() for p in hotkey_string.split('+'))

        for other_field_name in self._all_key_fields:
            if other_field_name == field_name:
                continue  

            other_hotkey = self._settings.get(other_field_name, "")
            if not other_hotkey:
                continue  

            other_keys = set(p.strip().upper() for p in other_hotkey.split('+'))

            if new_keys == other_keys:
                return (True,
                       f"'{hotkey_string}' is already bound to '{self._get_field_label(other_field_name)}'",
                       other_field_name)

        return False, None, None

    def _get_field_label(self, field_name):
        labels = {
            'solo_public_session_key': 'Solo Public Session',
            'select_unarmed_key': 'Select Unarmed',
            'toggle_crosshair_key': 'Toggle Crosshair',
            'ceo_buzzard_key': 'CEO Buzzard',
            'spawn_mc_bike_key': 'Spawn MC Bike',
            'request_sparrow_key': 'Request Sparrow',
            'return_sparrow_key': 'Return Sparrow',
            'call_mechanic_key': 'Call Mechanic',
            'mors_repair_all_key': 'Mors Repair All',
            'ghost_organization_key': 'Ghost Organization',
            'lester_off_radar_key': 'Lester Off Radar',
            'ceo_bribe_authorities_key': 'CEO Bribe Authorities',
            'cops_turn_blind_eye_key': 'Cops Turn Blind Eye',
            'drop_bst_key': 'Drop BST',
            'remove_stars_key': 'Remove Wanted Level',
            'quit_and_rejoin_ceo_key': 'Quit and Rejoin CEO',
            'reequip_outfit_key': 'Reequip Outfit',
            'activate_thermal_key': 'Activate Thermal',
            'vehicle_thermal_key': 'Vehicle Thermal',
            'rebuy_ammo_key': 'Rebuy Ammo',
            'open_snacks_key': 'Open Snacks',
            'kick_to_singleplayer_key': 'Kick to Singleplayer',
            'kill_gta_process_key': 'Kill GTA Process',
            'phone_key': 'Phone Key',
            'custom_macro_1_key': 'Custom Macro 1',
            'custom_macro_2_key': 'Custom Macro 2',
            'custom_macro_3_key': 'Custom Macro 3',
        }
        return labels.get(field_name, field_name.replace('_', ' ').title())