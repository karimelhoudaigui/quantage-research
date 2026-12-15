"""Create a local evidence bundle for one reviewed Pulser handoff fixture.

No model, QPU, candidate Python import, native Pasqal toolkit runner, or network.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from quantage.rydberg_native_capture import REFERENCE_CASES, capture_trusted_case


def main(argv: list[str] | None = None) -> int:
    """Write immutable input bytes and a manifest, refusing existing targets."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=sorted(REFERENCE_CASES), required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)

    bundle = capture_trusted_case(args.case)
    os.umask(0o077)
    args.out.mkdir(parents=False, exist_ok=False, mode=0o700)
    for name, payload in bundle.blobs.items():
        (args.out / name).write_bytes(payload)
    (args.out / "manifest.json").write_text(
        json.dumps(bundle.manifest, sort_keys=True, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    print(f"Captured {args.case}: {bundle.manifest['callback_audit']['status']}")
    print(f"Native toolkit acceptance: {bundle.manifest['native_acceptance']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
