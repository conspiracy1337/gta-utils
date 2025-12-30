import threading
import time
from process_utils import ProcessUtils
from constants import GLOBAL_DELAY

class MacroExecutor:
    def __init__(self, key_simulator, settings_manager):
        self._simulator = key_simulator
        self._settings = settings_manager
        self._is_executing = False
        self._lock = threading.Lock()
        self._currently_executing_macro = None  

        self._cancel_event = threading.Event()  

        self._script_running_checker = None  

        self._toggle_states = {'custom_macro_1': False, 'custom_macro_2': False, 'custom_macro_3': False}
        self._hold_flags = {'custom_macro_1': False, 'custom_macro_2': False, 'custom_macro_3': False}

        self._active_threads = []
        self._max_threads = 20  

    def is_executing(self):
        with self._lock:
            return self._is_executing

    def set_script_running_checker(self, checker):
        self._script_running_checker = checker

    def execute(self, macro_name):
        if self._script_running_checker and not self._script_running_checker():
            print(f"Script is paused - macro {macro_name} not executed")

            self._cancel_event.clear()
            return False

        with self._lock:
            if self._is_executing:
                if self._currently_executing_macro == macro_name:

                    print(f"Cancellation requested for '{macro_name}'")
                    self._cancel_event.set()
                    return "cancelled"
                else:

                    print(f"Cannot execute '{macro_name}': '{self._currently_executing_macro}' is already running")
                    return False

            self._is_executing = True
            self._currently_executing_macro = macro_name

        macro_func = self._get_macro_function(macro_name)
        if not macro_func:
            print(f"Unknown macro: {macro_name}")
            with self._lock:
                self._is_executing = False
            return False

        self._active_threads = [t for t in self._active_threads if t.is_alive()]

        if len(self._active_threads) >= self._max_threads:
            print(f"WARNING: Too many active macro threads ({len(self._active_threads)}). Skipping execution.")
            with self._lock:
                self._is_executing = False
                self._currently_executing_macro = None
            return False

        thread = threading.Thread(
            target=self._run_macro_thread_tracked,
            args=(macro_name, macro_func),
            daemon=True,
            name=f"Macro-{macro_name}"  

        )
        self._active_threads.append(thread)
        thread.start()
        return True

    def emergency_stop_all(self):
        print("=" * 50)
        print("EMERGENCY STOP ACTIVATED")
        print("=" * 50)

        with self._lock:

            self._cancel_event.set()

            if self._currently_executing_macro:
                print(f"Stopping macro: {self._currently_executing_macro}")
                self._currently_executing_macro = None

        print("All macros stopped")

    def _run_macro_thread_tracked(self, macro_name, macro_func):
        try:
            self._run_macro_thread(macro_name, macro_func)
        finally:

            current = threading.current_thread()
            if current in self._active_threads:
                self._active_threads.remove(current)

    def _run_macro_thread(self, macro_name, macro_func):
        try:
            print(f"-> executing {macro_name}")
            macro_func()
            print(f"-> {macro_name} completed")
        except Exception as e:
            print(f"Error executing {macro_name}: {e}")
        finally:
            with self._lock:
                self._is_executing = False
                self._currently_executing_macro = None
                self._cancel_event.clear()
                print(f"Macro thread finished: {macro_name}")

    def _get_macro_function(self, macro_name):
        macro_map = {
            'solo_public_session_key': self._solo_public_session,
            'kick_to_singleplayer_key': self._kick_to_singleplayer,
            'kill_gta_process_key': self._kill_gta_process,
            'ceo_buzzard_key': self._ceo_buzzard,
            'spawn_mc_bike_key': self._spawn_mc_bike,
            'request_sparrow_key': self._request_sparrow,
            'return_sparrow_key': self._return_sparrow,
            'call_mechanic_key': self._call_mechanic,
            'mors_repair_all_key': self._mors_repair_all,
            'ghost_organization_key': self._ghost_organization,
            'lester_off_radar_key': self._lester_off_radar,
            'ceo_bribe_authorities_key': self._ceo_bribe_authorities,
            'cops_turn_blind_eye_key': self._cops_turn_blind_eye,
            'drop_bst_key': self._drop_bst,
            'remove_stars_key': self._remove_stars,
            'quit_and_rejoin_ceo_key': self._quit_and_rejoin_ceo,
            'reequip_outfit_key': self._reequip_outfit,
            'activate_thermal_key': self._activate_thermal,
            'vehicle_thermal_key': self._vehicle_thermal,
            'rebuy_ammo_key': self._rebuy_ammo,
            'open_snacks_key': self._open_snacks,
            'ceo_outfit_toggle_key': self._ceo_outfit_toggle,
        }

        if macro_name in ['custom_macro_1_key', 'custom_macro_2_key', 'custom_macro_3_key']:
            slot = macro_name.replace('_key', '')
            return lambda: self._execute_custom_macro(slot)

        return macro_map.get(macro_name)

    def _interruptible_delay(self, seconds):
        end_time = time.time() + seconds
        while time.time() < end_time:
            if self._cancel_event.is_set():
                return True  

            time.sleep(min(0.1, end_time - time.time()))
        return False  

    def _execute_sequence(self, sequence):
        self._simulator.release_all_keys()

        for action in sequence:

            if self._cancel_event.is_set():
                print(f"Macro '{self._currently_executing_macro}' cancelled by user")
                return  

            action_type = action[0]

            if action_type == 'key':
                key = action[1]
                count = action[2] if len(action) > 2 else 1
                print(f"DEBUG [_execute_sequence]: Pressing key '{key}' x{count}")
                for _ in range(count):
                    self._simulator.press(key)
                    time.sleep(GLOBAL_DELAY / 1000)  

            elif action_type == 'scroll':
                direction = action[1]
                count = action[2] if len(action) > 2 else 1
                for _ in range(count):
                    self._simulator.scroll(direction)
                    time.sleep(0.005)  

            elif action_type == 'delay':
                if self._interruptible_delay(action[1]):
                    return  

    def _solo_public_session(self):
        ProcessUtils.suspend_for_duration(10)
        time.sleep(0.5)

    def _kick_to_singleplayer(self):
        is_blocked = ProcessUtils.toggle_internet_block()
        if is_blocked:
            print("→ GTA internet is now BLOCKED")
        else:
            print("→ GTA internet is now UNBLOCKED")
        time.sleep(0.5)

    def _kill_gta_process(self):
        ProcessUtils.kill_gta()
        time.sleep(0.5)

    def _ceo_buzzard(self):
        sequence = [
            ('key', 'M'),
            ('key', 'ENTER'),
            ('key', 'UP', 2),
            ('key', 'ENTER'),
            ('key', 'DOWN', 4),
            ('key', 'ENTER'),
            ('delay', 0.5),
        ]
        self._execute_sequence(sequence)

    def _spawn_mc_bike(self):
        sequence = [
            ('key', 'M'),
            ('key', 'ENTER', 2),
            ('delay', 0.5),
        ]
        self._execute_sequence(sequence)

    def _request_sparrow(self):
        sequence = [
            ('key', 'M'),
            ('key', 'DOWN', 3),
            ('key', 'ENTER'),
            ('key', 'UP', 2),
            ('key', 'ENTER'),
            ('key', 'DOWN'),
            ('key', 'ENTER'),
            ('delay', 0.5),
        ]
        self._execute_sequence(sequence)

    def _return_sparrow(self):
        sequence = [
            ('key', 'M'),
            ('key', 'DOWN', 3),
            ('key', 'ENTER'),
            ('key', 'UP', 2),
            ('key', 'ENTER'),
            ('key', 'DOWN', 3),
            ('key', 'ENTER'),
            ('key', 'UP', 2),
            ('key', 'ENTER'),
            ('delay', 0.5),
        ]
        self._execute_sequence(sequence)

    def _call_mechanic(self):
        phone_key = self._settings.get("phone_key")
        mechanic_up_count = self._settings.get("mechanic_up_count_value")

        if not phone_key or not mechanic_up_count:
            print("Missing Phone Key or Mechanic Up Count in settings!")
            return

        try:
            mechanic_up_count = int(mechanic_up_count)
        except ValueError:
            print("Invalid mechanic_up_count_value!")
            return

        sequence = [
            ('key', phone_key),
            ('delay', 0.5),
            ('key', 'UP'),
            ('delay', 0.05),
            ('key', 'RIGHT'),
            ('delay', 0.05),
            ('key', 'ENTER'),
            ('delay', 0.3),
            ('scroll', 'up', mechanic_up_count),
            ('delay', 0.05),
            ('key', 'ENTER'),
        ]
        self._execute_sequence(sequence)

    def _mors_repair_all(self):
        phone_key = self._settings.get("phone_key")
        print(f"DEBUG [mors_repair_all]: phone_key = '{phone_key}' (type: {type(phone_key).__name__})")
        mors_up_count = self._settings.get("mors_up_count_value")

        if not phone_key or not mors_up_count:
            print("Missing Phone Key or Mors Up Count in settings!")
            return

        try:
            mors_up_count = int(mors_up_count)
        except ValueError:
            print("Invalid mors_up_count_value!")
            return

        sequence = [
            ('key', phone_key),
            ('delay', 0.5),
            ('key', 'UP'),
            ('delay', 0.05),
            ('key', 'RIGHT'),
            ('delay', 0.05),
            ('key', 'ENTER'),
            ('delay', 0.3),
            ('scroll', 'up', mors_up_count),
            ('delay', 0.05),
            ('key', 'ENTER'),
            ('delay', 6),
            ('key', 'UP'),
            ('delay', 0.05),
            ('key', 'ENTER'),
            ('delay', 0.5),
        ]
        self._execute_sequence(sequence)

    def _ghost_organization(self):
        sequence = [
            ('key', 'M'),
            ('key', 'ENTER'),
            ('key', 'UP', 3),
            ('key', 'ENTER'),
            ('key', 'UP', 3),
            ('key', 'ENTER'),
            ('delay', 0.5),
        ]
        self._execute_sequence(sequence)

    def _lester_off_radar(self):
        phone_key = self._settings.get("phone_key")
        lester_up_count = self._settings.get("lester_up_count_value")

        if not phone_key or not lester_up_count:
            print("Missing Phone Key or Lester Up Count in settings!")
            return

        try:
            lester_up_count = int(lester_up_count)
        except ValueError:
            print("Invalid lester_up_count_value!")
            return

        sequence = [
            ('key', phone_key),
            ('delay', 0.5),
            ('key', 'UP'),
            ('delay', 0.05),
            ('key', 'RIGHT'),
            ('delay', 0.05),
            ('key', 'ENTER'),
            ('delay', 0.3),
            ('scroll', 'up', lester_up_count),
            ('delay', 0.05),
            ('key', 'ENTER'),
            ('delay', 6),
            ('key', 'DOWN', 2),
            ('delay', 0.05),
            ('key', 'ENTER'),
        ]
        self._execute_sequence(sequence)

    def _ceo_bribe_authorities(self):
        sequence = [
            ('key', 'M'),
            ('key', 'ENTER'),
            ('key', 'UP', 3),
            ('key', 'ENTER'),
            ('key', 'UP', 2),
            ('key', 'ENTER'),
            ('delay', 0.5),
        ]
        self._execute_sequence(sequence)

    def _cops_turn_blind_eye(self):
        phone_key = self._settings.get("phone_key")
        lester_up_count = self._settings.get("lester_up_count_value")

        if not phone_key or not lester_up_count:
            print("Missing Phone Key or Lester Up Count in settings!")
            return

        try:
            lester_up_count = int(lester_up_count)
        except ValueError:
            print("Invalid lester_up_count_value!")
            return

        sequence = [
            ('key', phone_key),
            ('delay', 0.5),
            ('key', 'UP'),
            ('delay', 0.05),
            ('key', 'RIGHT'),
            ('delay', 0.05),
            ('key', 'ENTER'),
            ('delay', 0.3),
            ('scroll', 'up', lester_up_count),
            ('delay', 0.05),
            ('key', 'ENTER'),
            ('delay', 6),
            ('key', 'UP'),
            ('delay', 0.05),
            ('key', 'ENTER'),
            ('delay', 0.5),
        ]
        self._execute_sequence(sequence)

    def _drop_bst(self):
        sequence = [
            ('key', 'M'),
            ('key', 'ENTER'),
            ('key', 'UP', 3),
            ('key', 'ENTER'),
            ('key', 'DOWN'),
            ('key', 'ENTER'),
            ('delay', 0.5),
        ]
        self._execute_sequence(sequence)

    def _remove_stars(self):
        phone_key = self._settings.get("phone_key")
        lester_up_count = self._settings.get("lester_up_count_value")

        if not phone_key or not lester_up_count:
            print("Missing Phone Key or Lester Up Count in settings!")
            return

        try:
            lester_up_count = int(lester_up_count)
        except ValueError:
            print("Invalid lester_up_count_value!")
            return

        sequence = [
            ('key', phone_key),
            ('delay', 0.5),
            ('key', 'UP'),
            ('delay', 0.05),
            ('key', 'RIGHT'),
            ('delay', 0.05),
            ('key', 'ENTER'),
            ('delay', 0.3),
            ('scroll', 'up', lester_up_count),
            ('delay', 0.05),
            ('key', 'ENTER'),
            ('delay', 6),
            ('key', 'DOWN'),
            ('delay', 0.05),
            ('key', 'ENTER'),
        ]
        self._execute_sequence(sequence)

    def _quit_and_rejoin_ceo(self):
        sequence = [
            ('key', 'M'),
            ('key', 'ENTER'),
            ('key', 'UP'),
            ('key', 'ENTER'),
            ('delay', 0.5),
            ('key', 'M'),
            ('key', 'DOWN'),
            ('key', 'ENTER'),
            ('key', 'ENTER', 2),
            ('delay', 0.5),
        ]
        self._execute_sequence(sequence)

    def _reequip_outfit(self):
        sequence = [
            ('key', 'M'),
            ('key', 'UP', 6),
            ('key', 'ENTER'),
            ('delay', 0.01),
            ('key', 'DOWN'),
            ('delay', 0.01),
            ('key', 'DOWN'),
            ('delay', 0.01),
            ('key', 'DOWN'),
            ('delay', 0.05),
            ('key', 'ENTER'),
            ('delay', 0.05),
            ('key', 'ENTER'),
            ('delay', 0.05),
            ('key', 'M'),
            ('delay', 0.5),
        ]
        self._execute_sequence(sequence)

    def _activate_thermal(self):
        sequence = [
            ('key', 'M'),
            ('key', 'UP', 6),
            ('key', 'ENTER'),
            ('key', 'DOWN'),
            ('key', 'ENTER'),
            ('key', 'DOWN', 4),
            ('key', 'SPACE'),
            ('key', 'M'),
            ('delay', 0.5),
        ]
        self._execute_sequence(sequence)

    def _vehicle_thermal(self):
        sequence = [
            ('key', 'M'),
            ('key', 'UP', 6),
            ('key', 'ENTER'),
            ('key', 'DOWN'),
            ('key', 'ENTER'),
            ('key', 'SPACE'),
            ('key', 'M'),
            ('delay', 0.5),
        ]
        self._execute_sequence(sequence)

    def _rebuy_ammo(self):
        unarmed_key = self._settings.get('select_unarmed_key', '1')
        if not unarmed_key or unarmed_key.strip() == '':
            unarmed_key = '1'

        sequence = [
            ('key', unarmed_key),
            ('delay', 0.05),
            ('key', 'M'),
            ('key', 'DOWN', 4),
            ('key', 'ENTER', 2),
            ('delay', 0.05),
            ('key', 'LEFT'),
            ('key', 'DOWN'),
            ('delay', 0.1),
            ('key', 'ENTER'),
            ('key', 'M'),
            ('delay', 0.5),
        ]
        self._execute_sequence(sequence)

    def _open_snacks(self):
        sequence = [
            ('key', 'M'),
            ('key', 'DOWN', 4),
            ('key', 'ENTER'),
            ('key', 'DOWN', 2),
            ('key', 'ENTER'),
            ('delay', 0.5),
        ]
        self._execute_sequence(sequence)

    def _ceo_outfit_toggle(self):
        sequence = [
            ('key', 'M'),
            ('key', 'ENTER'),
            ('key', 'DOWN'),
            ('key', 'ENTER'),
            ('key', 'DOWN'),
            ('key', 'ENTER'),
            ('key', 'RIGHT'),
            ('delay', 0.1),
            ('key', 'LEFT'),
            ('delay', 0.1),
            ('key', 'M'),
        ]
        self._execute_sequence(sequence)

    def _execute_custom_macro(self, slot_name):
        macro_data = self._settings.get(slot_name, {})
        if not macro_data or not macro_data.get('sequence'):
            print(f"Custom macro {slot_name} has no actions configured")
            return

        mode = macro_data.get('activation_mode', 'single')
        sequence = macro_data['sequence']

        if mode == 'single':

            self._execute_custom_sequence(sequence, release_keys=True)
        elif mode == 'hold':
            self._execute_hold_mode(slot_name, sequence)
        elif mode == 'toggle':
            self._execute_toggle_mode(slot_name, sequence)

    def _execute_custom_sequence(self, sequence, release_keys=False):
        if release_keys:
            self._simulator.release_all_keys()

        for action in sequence:
            if self._cancel_event.is_set():
                return

            action_type = action['type']

            if action_type == 'key':
                key = action['key']
                count = action.get('count', 1)
                for _ in range(count):
                    self._simulator.press(key)
                    time.sleep(GLOBAL_DELAY / 1000)

            elif action_type == 'delay':
                duration_ms = action['duration']
                if self._interruptible_delay(duration_ms / 1000):
                    return

            elif action_type == 'scroll':
                direction = action['direction']
                count = action.get('count', 1)
                for _ in range(count):
                    self._simulator.scroll(direction)
                    time.sleep(0.005)

    def _execute_hold_mode(self, slot_name, sequence):
        self._hold_flags[slot_name] = True
        print(f"Hold mode started for {slot_name}")

        while self._hold_flags[slot_name]:
            if self._cancel_event.is_set():
                break
            self._execute_custom_sequence(sequence)

        print(f"Hold mode ended for {slot_name}")

    def _execute_toggle_mode(self, slot_name, sequence):
        self._toggle_states[slot_name] = not self._toggle_states[slot_name]

        if self._toggle_states[slot_name]:
            print(f"Toggle mode ON for {slot_name}")
            while self._toggle_states[slot_name]:
                if self._cancel_event.is_set():
                    self._toggle_states[slot_name] = False
                    break
                self._execute_custom_sequence(sequence)
        else:
            print(f"Toggle mode OFF for {slot_name}")

    def stop_hold_mode(self, slot_name):
        if slot_name in self._hold_flags:
            self._hold_flags[slot_name] = False