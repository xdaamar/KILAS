import os
import sys
import time
import socket
import signal
import subprocess
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, Tuple
from core.config import BASE_DIR, LABS_BY_ID, target_url

IS_WINDOWS = os.name == "nt"
# POSIX: a new session keeps terminal Ctrl+C aimed at the dashboard only.
# Windows: a hidden console of its own + own process group gives the lab the same
# independence, while grandchildren (e.g. injected commands) inherit that console.
LAB_START_FLAGS = (
    {"creationflags": subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP}
    if IS_WINDOWS else {"preexec_fn": os.setsid}
)

def _taskkill(pid: int):
    """Windows stand-in for killpg: /T takes the whole child tree (e.g. injected commands) down."""
    subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                   creationflags=subprocess.CREATE_NO_WINDOW)

def _listener_pids(port: int) -> set:
    """Windows has no fuser: owning PIDs come straight from netstat columns
    (Proto, Local, Foreign, State, PID); a listener's foreign address is always the zero one."""
    out = subprocess.run(["netstat", "-ano", "-p", "tcp"], capture_output=True, text=True, errors="replace",
                         creationflags=subprocess.CREATE_NO_WINDOW).stdout
    pids = set()
    for line in out.splitlines():
        cols = line.split()
        if len(cols) == 5 and cols[1].endswith(f":{port}") and cols[2] in ("0.0.0.0:0", "[::]:0"):
            pids.add(cols[4])
    pids.discard("0")
    return pids

class LabProcessManager:
    """Spawns, health-checks, and cleanly terminates isolated local lab processes."""

    def __init__(self):
        self._processes: Dict[str, subprocess.Popen] = {}
        self._start_times: Dict[str, float] = {}
        self._alive: Dict[str, bool] = {}

    def is_port_in_use(self, port: int, timeout: float = 0.25) -> bool:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            return s.connect_ex(("127.0.0.1", port)) == 0

    def wait_for_port(self, port: int, timeout: float = 5.0) -> bool:
        deadline = time.time() + timeout
        while time.time() < deadline:
            if self.is_port_in_use(port):
                return True
            time.sleep(0.2)
        return False

    def _probe(self, lab_id: str) -> Tuple[str, bool]:
        lab = LABS_BY_ID.get(lab_id)
        return lab_id, bool(lab and self.is_port_in_use(lab["port"]))

    def refresh(self, lab_ids=None):
        """Probes many ports concurrently and caches the result for get_status calls."""
        ids = list(lab_ids if lab_ids is not None else LABS_BY_ID)
        if not ids:
            return
        with ThreadPoolExecutor(max_workers=min(16, len(ids))) as pool:
            self._alive.update(pool.map(self._probe, ids))

    def start_lab(self, lab_id: str) -> Tuple[bool, str]:
        lab = LABS_BY_ID.get(lab_id)
        if not lab:
            return False, f"Lab '{lab_id}' not found in registry."

        port = lab["port"]
        lab_dir = os.path.join(BASE_DIR, "labs", lab_id)
        app_file = os.path.join(lab_dir, "app.py")
        if not os.path.exists(app_file):
            return False, f"Lab runner file not found at {app_file}"

        if self.is_running(lab_id):
            return True, f"Lab '{lab['name']}' is already running on port {port}."

        if self.is_port_in_use(port):
            self.stop_lab(lab_id)
            time.sleep(0.5)

        log_dir = os.path.join(BASE_DIR, "data", "logs")
        os.makedirs(log_dir, exist_ok=True)
        env = {**os.environ, "PYTHONUNBUFFERED": "1", "LAB_PORT": str(port)}

        try:
            with open(os.path.join(log_dir, f"{lab_id}.log"), "a", encoding="utf-8") as log_file:
                proc = subprocess.Popen(
                    [sys.executable, app_file, "--port", str(port)],
                    cwd=lab_dir,
                    stdout=log_file,
                    stderr=subprocess.STDOUT,
                    env=env,
                    **LAB_START_FLAGS,
                )
            self._processes[lab_id] = proc
            self._start_times[lab_id] = time.time()
            self._alive[lab_id] = self.wait_for_port(port, timeout=6.0)
            if self._alive[lab_id]:
                return True, f"Lab '{lab['name']}' successfully started on {target_url(port)}"
            return False, f"Lab process started (PID {proc.pid}) but port {port} did not respond within timeout."
        except Exception as e:
            return False, f"Failed to launch lab process: {e}"

    def _terminate(self, proc: subprocess.Popen):
        if IS_WINDOWS:
            _taskkill(proc.pid)
            try:
                proc.wait(timeout=3.0)
            except Exception:
                pass
            return
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
            proc.wait(timeout=3.0)
        except Exception:
            try:
                os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
            except Exception:
                pass

    def stop_lab(self, lab_id: str) -> Tuple[bool, str]:
        lab = LABS_BY_ID.get(lab_id)
        if not lab:
            return False, f"Lab '{lab_id}' not found in registry."

        proc = self._processes.pop(lab_id, None)
        self._start_times.pop(lab_id, None)
        port_active = self.is_port_in_use(lab["port"])

        if proc:
            self._terminate(proc)
        elif port_active:
            # Leftover process from a previous dashboard run
            if IS_WINDOWS:
                for pid in _listener_pids(lab["port"]):
                    _taskkill(pid)
            else:
                subprocess.run(["fuser", "-k", f"{lab['port']}/tcp"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        if proc or port_active:
            time.sleep(0.2)
        self._alive[lab_id] = self.is_port_in_use(lab["port"])
        return True, f"Lab '{lab_id}' stopped."

    def is_running(self, lab_id: str) -> bool:
        if lab_id not in self._alive:
            self.refresh([lab_id])
        alive = self._alive.get(lab_id, False)
        proc = self._processes.get(lab_id)
        if not alive and proc and proc.poll() is not None:
            self._processes.pop(lab_id, None)
            self._start_times.pop(lab_id, None)
        return alive

    def get_status(self, lab_id: str) -> dict:
        lab = LABS_BY_ID.get(lab_id)
        if not lab:
            return {"running": False, "port": None, "target_url": None, "uptime_seconds": 0}

        running = self.is_running(lab_id)
        started = self._start_times.get(lab_id)
        return {
            "lab_id": lab_id,
            "running": running,
            "port": lab["port"],
            "target_url": target_url(lab["port"]) if running else None,
            "uptime_seconds": int(time.time() - started) if running and started else 0,
        }

    def stop_all(self):
        for lab_id in LABS_BY_ID:
            self.stop_lab(lab_id)

process_manager = LabProcessManager()
