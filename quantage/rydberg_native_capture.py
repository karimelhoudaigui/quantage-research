"""Capture a pinned trusted Pulser builder and native-style callback as evidence.

The builder and callback in this file are reviewed development controls. This
module does not load externally generated Python or execute the Pasqal toolkit.
The resulting bundle is evidence about the local SDK handoff, not a native
Pasqal-toolkit acceptance decision or an independent scientific experiment.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Final

from .rydberg_contract import BASIS, sha256
from .rydberg_handoff import (
    CALLBACK_ENTRYPOINT,
    COUNT_CONVENTION,
    SCHEMA,
    audit_callback_trace,
    required_probe_counts,
)
from .rydberg_sdk import PULSER_VERSION


SITES: Final = (
    ("zeta", (0.0, 0.0)),
    ("alpha", (6.0, 0.0)),
    ("mid", (2.0, 6.0)),
)
PULSES: Final = (
    (176, 2.1, -1.5, 0.37),
    (292, 3.2, 1.5, -0.9),
)
FIXTURE_ROOT: Final = (
    Path(__file__).resolve().parents[1]
    / "runs" / "20261130-p2-ryd-02-prototype" / "development" / "cases"
)
INPUT_NAMES: Final = (
    "source.json", "contract.json", "declaration.json", "sequence.raw", "observable.json"
)
REFERENCE_CASES: Final = {
    "positive": "asymmetric-pair",
    "permuted": "register-permutation",
    "wrong_pair": "asymmetric-pair",
    "timing_drift": "asymmetric-pair",
}


@dataclass(frozen=True)
class CaptureBundle:
    """Captured bytes and an auditable result for a trusted development case."""

    case_id: str
    blobs: dict[str, bytes]
    manifest: dict


def _build_native_sequence(case_id: str):
    """Build a real Pulser sequence independently of QuantAge's compiler."""
    import pulser
    from pulser.devices import AnalogDevice

    if pulser.__version__ != PULSER_VERSION:
        raise RuntimeError(f"Pulser version mismatch: {pulser.__version__!r}")
    atoms = tuple(reversed(SITES)) if case_id == "permuted" else SITES
    sequence = pulser.Sequence(pulser.Register(dict(atoms)), AnalogDevice)
    sequence.declare_channel("control", "rydberg_global")
    pulses = PULSES
    if case_id == "timing_drift":
        pulses = ((180, *PULSES[0][1:]), PULSES[1])
    for duration, amplitude, detuning, phase in pulses:
        sequence.add(
            pulser.Pulse.ConstantPulse(duration, amplitude, detuning, phase),
            "control",
            protocol="no-delay",
        )
    sequence.measure(BASIS)
    return sequence


def _trusted_native_callback(counts: dict[str, int], site_order: tuple[str, ...],
                             pair: tuple[str, str]) -> float:
    """Native-style count callback for one named pair, using SDK site order."""
    first, second = (site_order.index(site_id) for site_id in pair)
    total = sum(counts.values())
    if total <= 0:
        raise ValueError("native callback received no counts")
    matching = sum(
        count for bits, count in counts.items()
        if bits[first] == "1" and bits[second] == "1"
    )
    return matching / total


def capture_trusted_case(case_id: str, fixture_root: Path = FIXTURE_ROOT) -> CaptureBundle:
    """Execute a fixed, reviewed builder and callback on public count probes.

    A captured trace is not worker attestation: the source checksum only binds
    reported bytes. Native toolkit acceptance is intentionally NOT_EVALUATED.
    """
    if case_id not in REFERENCE_CASES:
        raise ValueError(f"unknown trusted development case: {case_id!r}")
    directory = fixture_root / REFERENCE_CASES[case_id]
    source, contract, declaration, _recorded_sequence, observable = (
        (directory / filename).read_bytes() for filename in INPUT_NAMES
    )

    sequence = _build_native_sequence(case_id)
    exported = sequence.to_abstract_repr().encode("utf-8")
    actual_order = tuple(sequence.register.qubit_ids)
    pair = ("zeta", "alpha") if case_id == "wrong_pair" else ("zeta", "mid")

    def compute_observable(counts: dict[str, int]) -> float:
        """The one-argument callback used by the Pasqal toolkit interface."""
        return _trusted_native_callback(counts, actual_order, pair)

    # The source captured here is the fixed, reviewed implementation containing
    # _build_native_sequence and _trusted_native_callback, never a user path.
    callback_source = Path(__file__).read_bytes()
    trace = json.dumps({
        "schema_version": SCHEMA,
        "sequence_sha256": sha256(exported),
        "callback_sha256": sha256(callback_source),
        "entrypoint": CALLBACK_ENTRYPOINT,
        "site_order": list(actual_order),
        "bitstring_convention": COUNT_CONVENTION,
        "probes": [
            {"counts": counts, "reported": compute_observable(counts)}
            for counts in required_probe_counts(actual_order)
        ],
    }, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")

    comparison = audit_callback_trace(
        source, contract, declaration, exported, observable, callback_source, trace,
    )
    blobs = dict(zip(INPUT_NAMES, (source, contract, declaration, exported, observable)))
    blobs.update({"callback_source.py": callback_source, "callback_trace.json": trace})
    manifest = {
        "schema_version": "p2-native-capture/1",
        "case_id": case_id,
        "trusted_development_fixture": True,
        "pulser_version": PULSER_VERSION,
        "actual_site_order": list(actual_order),
        "callback_pair": list(pair),
        "sdk_sequence_constructed": True,
        "pasqal_toolkit_controls": "NOT_EXECUTED",
        "native_acceptance": "NOT_EVALUATED",
        "qpu_jobs": 0,
        "inference_calls": 0,
        "files_sha256": {name: sha256(value) for name, value in blobs.items()},
        "callback_audit": comparison,
        "scope": "trusted local Pulser builder, callback probes, supplied contract; no toolkit runner",
    }
    return CaptureBundle(case_id, blobs, manifest)
