import os
import sys
import time
import socket
import subprocess
import signal
from typing import Dict, Optional, Tuple
from core.config import BASE_DIR, LABS_BY_ID

class LabProcessManager:
    """
    Manages spawning, health-checking, and cleanly terminating
    isolated local lab processes.
    """
    def __init__(self):
        self._processes: Dict[str, subprocess.Popen] = {}
        self._start_times: Dict[str, float] = {}

    def is_port_in_use(self, port: int) -> bool:
        """Checks if a TCP port is currently occupied."""
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.5)
            return s.connect_ex(("127.0.0.1", port)) == 0

    def wait_for_port(self, port: int, timeout: float = 5.0) -> bool:
        """Polls until port begins responding or timeout expires."""
        start = time.time()
        while time.time() - start < timeout:
            if self.is_port_in_use(port):
                return True
            time.sleep(0.2)
        return False

    def start_lab(self, lab_id: str) -> Tuple[bool, str]:
        """
        Launches target lab app.py in background subprocess.
        Returns (success: bool, message: str).
        """
        lab = LABS_BY_ID.get(lab_id)
        if not lab:
            return False, f"Lab '{lab_id}' not found in registry."

        port = lab["port"]
        lab_dir = os.path.join(BASE_DIR, "labs", lab_id)
        app_file = os.path.join(lab_dir, "app.py")

        if not os.path.exists(app_file):
            return False, f"Lab runner file not found at {app_file}"

        # If already running and port active, return success
        if self.is_running(lab_id):
            return True, f"Lab '{lab['name']}' is already running on port {port}."

        # If port is used by stale process, stop it first
        if self.is_port_in_use(port):
            self.stop_lab(lab_id)
            time.sleep(0.5)

        log_dir = os.path.join(BASE_DIR, "data", "logs")
        os.makedirs(log_dir, exist_ok=True)
        log_file = open(os.path.join(log_dir, f"{lab_id}.log"), "a", encoding="utf-8")

        env = os.environ.copy()
        env["PYTHONUNBUFFERED"] = "1"
        env["LAB_PORT"] = str(port)

        try:
            proc = subprocess.Popen(
                [sys.executable, app_file, "--port", str(port)],
                cwd=lab_dir,
                stdout=log_file,
                stderr=subprocess.STDOUT,
                env=env,
                preexec_fn=os.setsid if hasattr(os, "setsid") else None
            )
            self._processes[lab_id] = proc
            self._start_times[lab_id] = time.time()

            # Wait up to 6 seconds for the service to bind and respond
            if self.wait_for_port(port, timeout=6.0):
                return True, f"Lab '{lab['name']}' successfully started on http://127.0.0.1:{port}"
            else:
                return False, f"Lab process started (PID {proc.pid}) but port {port} did not respond within timeout."
        except Exception as e:
            return False, f"Failed to launch lab process: {str(e)}"

    def stop_lab(self, lab_id: str) -> Tuple[bool, str]:
        """
        Gracefully stops a running lab process.
        """
        lab = LABS_BY_ID.get(lab_id)
        port = lab["port"] if lab else None

        proc = self._processes.get(lab_id)
        if proc:
            try:
                if hasattr(os, "killpg") and hasattr(os, "getpgid"):
                    os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
                else:
                    proc.terminate()
                proc.wait(timeout=3.0)
            except Exception:
                try:
                    if hasattr(os, "killpg") and hasattr(os, "getpgid"):
                        os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
                    else:
                        proc.kill()
                except Exception:
                    pass
            finally:
                self._processes.pop(lab_id, None)
                self._start_times.pop(lab_id, None)

        # Fallback check on port
        if port and self.is_port_in_use(port):
            # Try to kill leftover process on port using fuser / pkill if possible
            try:
                subprocess.run(["fuser", "-k", f"{port}/tcp"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except Exception:
                pass

        time.sleep(0.3)
        return True, f"Lab '{lab_id}' stopped."

    def is_running(self, lab_id: str) -> bool:
        """Checks if process is running and its assigned port is listening."""
        lab = LABS_BY_ID.get(lab_id)
        if not lab:
            return False

        proc = self._processes.get(lab_id)
        port_active = self.is_port_in_use(lab["port"])

        if proc and proc.poll() is None and port_active:
            return True
        elif port_active:
            # Process was started externally or survives
            return True
        else:
            if proc and proc.poll() is not None:
                self._processes.pop(lab_id, None)
                self._start_times.pop(lab_id, None)
            return False

    def get_status(self, lab_id: str) -> dict:
        """Returns detailed live status of a lab."""
        lab = LABS_BY_ID.get(lab_id)
        if not lab:
            return {"running": False, "port": None, "uptime": 0}

        running = self.is_running(lab_id)
        uptime = 0
        if running and lab_id in self._start_times:
            uptime = int(time.time() - self._start_times[lab_id])

        return {
            "lab_id": lab_id,
            "running": running,
            "port": lab["port"],
            "target_url": f"http://127.0.0.1:{lab['port']}" if running else None,
            "uptime_seconds": uptime
        }

    def stop_all(self):
        """Cleanly shuts down all active lab processes."""
        for lab_id in list(self._processes.keys()):
            self.stop_lab(lab_id)

# Global singleton manager instance
process_manager = LabProcessManager()
