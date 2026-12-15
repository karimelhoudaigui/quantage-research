"""Execute an agent command under a POSIX wall-time bound.

This bounds process lifetime, not API charges. The child starts in its own
process group so a timeout attempts to terminate its descendants as well.
"""
from __future__ import annotations

import os
from pathlib import Path
import signal
import subprocess
import sys


TIMEOUT_EXIT_CODE = 124
INTERRUPTED_EXIT_CODE = 130


def _terminate_group(process: subprocess.Popen[bytes]) -> None:
    """Stop the process group, escalate after a grace period, and reap it."""
    if process.poll() is not None:
        return
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    try:
        process.wait(timeout=2)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait()


def run(argv: list[str]) -> int:
    """Run a bounded child with stdin/out/err redirected to explicit files."""
    if len(argv) < 7 or argv[5] != "--":
        raise ValueError(
            "usage: limit_agent_runtime SECONDS EVENTS STDERR PROMPT -- COMMAND..."
        )
    duration = int(argv[1])
    if not 1 <= duration <= 7200:
        raise ValueError("timeout must be in [1, 7200] seconds")
    events, errors, prompt = map(Path, argv[2:5])
    command = argv[6:]
    if not command:
        raise ValueError("missing child command")
    with prompt.open("rb") as source, events.open("wb") as stdout, errors.open("wb") as stderr:
        process = subprocess.Popen(
            command,
            stdin=source,
            stdout=stdout,
            stderr=stderr,
            start_new_session=True,
        )
        try:
            return process.wait(timeout=duration)
        except subprocess.TimeoutExpired:
            _terminate_group(process)
            stderr.write(b"QuantAge supervisor: wall-time limit exceeded\n")
            return TIMEOUT_EXIT_CODE
        except KeyboardInterrupt:
            _terminate_group(process)
            stderr.write(b"QuantAge supervisor: interrupted\n")
            return INTERRUPTED_EXIT_CODE


if __name__ == "__main__":
    try:
        sys.exit(run(sys.argv))
    except (OSError, ValueError) as error:
        print(f"QuantAge supervisor error: {error}", file=sys.stderr)
        sys.exit(2)
