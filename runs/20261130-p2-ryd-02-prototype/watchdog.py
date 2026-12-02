"""RSS watchdog for the trusted development harness on macOS.

The process uses a single Python worker. This sampled RSS cap does not
provide containment for arbitrary candidate code or an aggregate tree cap.
"""

import json
from pathlib import Path
import subprocess
import sys
import time


def main():
    output = Path(sys.argv[1])
    argv = ["/opt/homebrew/bin/python3.11", "-m", "scripts.run_p2_ryd_development", "--output", str(output)]
    cap_kib = 1024 * 1024
    deadline = time.monotonic() + 75
    peak_kib = 0
    reason = None
    with subprocess.Popen(argv) as process:
        while process.poll() is None:
            if time.monotonic() >= deadline:
                reason = "wall time exceeded"
            else:
                record = subprocess.run(
                    ["/bin/ps", "-o", "rss=", "-p", str(process.pid)],
                    capture_output=True, text=True, timeout=2, check=False,
                )
                if record.stdout.strip().isdecimal():
                    peak_kib = max(peak_kib, int(record.stdout))
                elif process.poll() is None:
                    reason = "RSS sampling unavailable"
                if peak_kib > cap_kib:
                    reason = "RSS cap exceeded"
            if reason:
                process.kill()
                break
            time.sleep(0.05)
        exit_code = process.wait()
    event = {
        "child_argv": argv, "wall_seconds_cap": 75, "sample_interval_seconds": 0.05,
        "cap_kib": cap_kib, "observed_peak_kib": peak_kib, "exit_code": exit_code, "limit_event": reason,
    }
    (output / "resource-observation.json").write_text(json.dumps(event, indent=2) + "\n")
    return 1 if reason else exit_code


if __name__ == "__main__":
    raise SystemExit(main())
