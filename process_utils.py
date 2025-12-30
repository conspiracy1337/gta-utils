import psutil
import time
import os
import sys
import ctypes
import subprocess
import threading

class ProcessUtils:
    PROCESS_NAME = 'GTA5.exe'

    _internet_blocked = False
    _internet_block_lock = threading.Lock()
    _active_adapter_name = None  

    @staticmethod
    def find_gta_process():
        try:
            for proc in psutil.process_iter(['pid', 'name', 'exe']):
                try:
                    if proc.info['name'] == ProcessUtils.PROCESS_NAME:
                        return proc
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
        except Exception as e:
            print(f"Error iterating processes: {e}")
        return None

    @staticmethod
    def get_gta_network_adapter():
        gta_process = ProcessUtils.find_gta_process()
        if not gta_process:
            print("GTA5.exe not running")
            return None

        try:

            connections = gta_process.net_connections()
            if not connections:
                print("No network connections found for GTA5.exe")
                return None

            gta_local_ips = set()
            for conn in connections:
                if conn.laddr:
                    ip = conn.laddr.ip

                    if ip not in ['127.0.0.1', '::1', '0.0.0.0', '::']:
                        gta_local_ips.add(ip)

            if not gta_local_ips:
                print("GTA5.exe not using any non-localhost IPs")
                return None

            print(f"GTA5.exe using IPs: {gta_local_ips}")

            net_if_addrs = psutil.net_if_addrs()
            for adapter_name, addresses in net_if_addrs.items():
                for addr in addresses:
                    if addr.family == 2:  

                        if addr.address in gta_local_ips:
                            print(f"Found adapter for GTA: {adapter_name} ({addr.address})")
                            return adapter_name

            print("Could not match GTA IP to any adapter")
            return None

        except (psutil.AccessDenied, psutil.NoSuchProcess) as e:
            print(f"Error accessing GTA process: {e}")
            return None

    @staticmethod
    def is_running_as_admin():
        try:
            return ctypes.windll.shell32.IsUserAnAdmin()
        except Exception as e:
            print(f"Error checking admin status: {e}")
            return False

    @staticmethod
    def restart_with_admin():
        executable = sys.executable
        params = " ".join([f'"{arg}"' for arg in sys.argv])
        try:
            subprocess.run(
                ["powershell", "Start-Process", executable, "-ArgumentList", params, "-Verb", "RunAs"],
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            sys.exit(0)
        except Exception as e:
            print(f"Failed to restart with admin privileges: {e}")
            sys.exit(1)

    @staticmethod
    def _get_active_network_adapter():
        ps_command = """
        Get-NetIPInterface |
        Where-Object {$_.ConnectionState -eq 'Connected' -and $_.AddressFamily -eq 'IPv4'} |
        Sort-Object InterfaceMetric |
        Select-Object -First 1 -ExpandProperty InterfaceAlias
        """
        try:
            result = subprocess.run(
                ['powershell', '-Command', ps_command],
                capture_output=True,
                text=True,
                timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            if result.returncode == 0 and result.stdout.strip():
                adapter_name = result.stdout.strip()
                print(f"Found primary adapter (lowest metric): {adapter_name}")
                return adapter_name
        except Exception as e:
            print(f"PowerShell metric detection failed: {e}")

        try:
            result = subprocess.run(
                ['netsh', 'interface', 'show', 'interface'],
                capture_output=True,
                text=True,
                timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW
            )

            for line in result.stdout.split('\n'):
                if 'Connected' in line and 'Dedicated' in line:

                    parts = line.split()
                    if len(parts) >= 4:
                        return ' '.join(parts[3:])  

        except Exception as e:
            print(f"Error getting active adapter: {e}")

        return None

    @staticmethod
    def suspend_for_duration(duration_seconds):
        gta_process = ProcessUtils.find_gta_process()

        if not gta_process:
            print("GTA5.exe process not found.")
            return False

        try:
            print(f"Found GTA5.exe process (PID: {gta_process.info['pid']}). Suspending for {duration_seconds} seconds...")
            gta_process.suspend()
            time.sleep(duration_seconds)
            gta_process.resume()
            print("GTA5.exe process resumed.")
            return True
        except Exception as e:
            print(f"Error suspending/resuming GTA5: {e}")
            return False

    @staticmethod
    def toggle_internet_block():
        with ProcessUtils._internet_block_lock:
            if ProcessUtils._internet_blocked:
                ProcessUtils._unblock_internet()
                return False
            else:
                ProcessUtils._block_internet()
                return True

    @staticmethod
    def get_internet_block_status():
        with ProcessUtils._internet_block_lock:
            return ProcessUtils._internet_blocked

    @staticmethod
    def _block_internet():
        if not ProcessUtils.is_running_as_admin():
            print("ERROR: Not running as administrator. Cannot disable network adapter.")
            return

        adapter_name = ProcessUtils.get_gta_network_adapter()
        if not adapter_name:
            print("Could not determine which adapter GTA5 is using")
            return

        try:
            import wmi
            ProcessUtils._active_adapter_name = adapter_name
            print(f"Disabling adapter: {adapter_name}...")

            c = wmi.WMI()
            for nic in c.Win32_NetworkAdapter():
                if nic.NetConnectionID == adapter_name:
                    result = nic.Disable()
                    if result == (0,):  

                        ProcessUtils._internet_blocked = True

                        try:
                            from settings_manager import SettingsManager
                            settings = SettingsManager()
                            settings.set('_disabled_adapter_name', adapter_name)
                        except Exception as e:
                            print(f"Warning: Could not persist adapter name: {e}")

                        print(f"✓ Network adapter '{adapter_name}' disabled")
                        return
                    else:
                        print(f"Failed to disable adapter. WMI error code: {result}")
                        return

            print(f"Adapter '{adapter_name}' not found in WMI")

        except ImportError:
            print("ERROR: 'wmi' library not installed. Run: pip install wmi pywin32")
        except Exception as e:
            print(f"Error disabling network adapter: {e}")

    @staticmethod
    def _unblock_internet():
        adapter_name = ProcessUtils._active_adapter_name

        if not adapter_name:
            print("No adapter name stored. Checking settings...")
            try:
                from settings_manager import SettingsManager
                settings = SettingsManager()
                adapter_name = settings.get('_disabled_adapter_name')
            except Exception as e:
                print(f"Could not retrieve adapter name: {e}")

        if not adapter_name:
            print("No disabled adapter to re-enable.")
            return

        try:
            import wmi
            print(f"Re-enabling network adapter: {adapter_name}...")

            c = wmi.WMI()
            for nic in c.Win32_NetworkAdapter():
                if nic.NetConnectionID == adapter_name:
                    result = nic.Enable()
                    if result == (0,):  

                        ProcessUtils._internet_blocked = False
                        ProcessUtils._active_adapter_name = None

                        try:
                            from settings_manager import SettingsManager
                            settings = SettingsManager()
                            settings.delete('_disabled_adapter_name')
                        except Exception as e:
                            print(f"Warning: Could not remove persisted adapter name: {e}")

                        print(f"✓ Network adapter '{adapter_name}' re-enabled")
                        return
                    else:
                        print(f"Failed to enable adapter. WMI error code: {result}")
                        return

            print(f"Adapter '{adapter_name}' not found in WMI")

        except ImportError:
            print("ERROR: 'wmi' library not installed. Run: pip install wmi pywin32")
        except Exception as e:
            print(f"Error re-enabling network adapter: {e}")

    @staticmethod
    def kill_gta():
        gta_process = ProcessUtils.find_gta_process()

        if not gta_process:
            print("GTA5.exe process not found.")
            return False

        try:
            print(f"Killing GTA5 process (PID: {gta_process.info['pid']})...")
            gta_process.terminate()
            print("GTA5 process terminated.")
            return True
        except Exception as e:
            print(f"Error killing GTA5: {e}")
            return False

    @staticmethod
    def cleanup_network_adapter():
        try:
            from settings_manager import SettingsManager
            settings = SettingsManager()
            adapter_name = settings.get('_disabled_adapter_name')

            if adapter_name:
                print(f"Found disabled adapter from previous session: {adapter_name}")
                ProcessUtils._active_adapter_name = adapter_name
                ProcessUtils._unblock_internet()
                print("Network adapter cleanup complete.")
        except Exception as e:
            error_msg = f"Failed to re-enable network adapter: {e}\n\nPlease manually enable your network adapter in Network Connections."
            print(error_msg)

            try:
                from PyQt5.QtWidgets import QMessageBox
                QMessageBox.warning(None, "Network Adapter Cleanup Failed", error_msg)
            except:
                pass  

    @staticmethod
    def cleanup_firewall_rules():
        ProcessUtils.cleanup_network_adapter()

    @staticmethod
    def is_gta_window_focused():
        import ctypes
        try:

            hwnd = ctypes.windll.user32.GetForegroundWindow()

            length = ctypes.windll.user32.GetWindowTextLengthW(hwnd)
            buffer = ctypes.create_unicode_buffer(length + 1)
            ctypes.windll.user32.GetWindowTextW(hwnd, buffer, length + 1)

            window_title = buffer.value.lower()
            return 'grand theft auto v' in window_title or 'gta' in window_title
        except Exception as e:
            print(f"Error checking window focus: {e}")
            return False