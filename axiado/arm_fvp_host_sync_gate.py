import os
import subprocess
import time

class arm_fvp_host_sync_gate:

    ROBOT_LISTENER_API_VERSION = 3

    def __init__(self):
        print("[SYNC GATE] Listener initialized")
        self.host = os.getenv("SYNC_HOST", "10.106.0.85")
        self.user = os.getenv("SYNC_USER", "axiado")
        self.password = os.getenv("SYNC_PASSWORD", "Password123")
        self.remote_file = os.getenv("SYNC_FILE", "/tmp/axiado_ci_sync")
        self.interval = int(os.getenv("SYNC_INTERVAL", "2"))

    def start_keyword(self, data, result):
        # Only check before each boot operation.
        if data.name != "run_boot":
            return

        host = os.getenv("SYNC_HOST", "10.106.0.85")
        user = os.getenv("SYNC_USER", "axiado")
        password = os.getenv("SYNC_PASSWORD", "Password123")
        remote_file = os.getenv("SYNC_FILE", "/tmp/axiado_ci_sync")
        interval = int(os.getenv("SYNC_INTERVAL", "2"))

        boot_name = data.args[0] if data.args else "Unknown"

        print(
            f"\n[SYNC GATE] Before boot: {boot_name}"
        )

        print(
            f"[SYNC GATE] Checking "
            f"{user}@{host}:{remote_file}"
        )

        while True:
            try:
                ret = subprocess.run(
                    [
                        "sshpass", "-e",
                        "ssh",
                        "-o", "StrictHostKeyChecking=accept-new",
                        "-o", "ConnectTimeout=5",
                        f"{user}@{host}",
                        f"test -f '{remote_file}'"
                    ],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    timeout=10,
                    env={
                        **os.environ,
                        "SSHPASS": password
                    }
                )

                if ret.returncode == 0:
                    print(
                        f"[SYNC GATE] Sync file exists. "
                        f"Starting boot: {boot_name}"
                    )
                    return

            except (subprocess.TimeoutExpired, OSError):
                pass

            print(
                f"[SYNC GATE] Sync file not ready. "
                f"Boot '{boot_name}' is waiting..."
            )

            time.sleep(interval)
