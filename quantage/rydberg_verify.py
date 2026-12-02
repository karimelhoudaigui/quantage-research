"""Verification over the actual bytes of an ideal, data-only Pulser submission."""

import argparse
from dataclasses import asdict
from itertools import combinations
import json
import math
import os
from pathlib import Path
import stat

from .rydberg_contract import (
    BASIS, C6_ANG, CHANNEL, InvalidData, MAX_BYTES, PROFILE,
    RYDBERG_LEVEL, SCHEMA, SourceMismatch, UnresolvedContract, load_contract,
    load_declaration, load_observable, observable_bytes, sha256,
)

LEVELS = {
    "reference.structure": "L1",
    "declaration.structure": "L1",
    "observable.structure": "L1",
    "declaration.fidelity": "L2",
    "observable.execution": "L2",
    "sequence.fidelity": "L2",
    "math.hamiltonian": "L3",
    "sdk.extraction": "L4",
    "device.local": "L5",
    "simulation.ideal": "L6",
    "qpu": "L7",
}
ABS_TOL = 1e-9
REL_TOL = 1e-10
PHASE_TOL = 1e-9
OPERATOR_TOL = 1e-9
HERMITICITY_TOL = 1e-12
DYNAMICS_TOL = 1e-8


def _close(a, b):
    return abs(a - b) <= ABS_TOL + REL_TOL * max(abs(a), abs(b))


def _phase_close(a, b):
    return abs(math.remainder(a - b, math.tau)) <= PHASE_TOL


def _difference(path, expected, observed, tolerance=None):
    return {"path": path, "expected": expected, "observed": observed, "tolerance": tolerance}


def _check(check_id, status, evidence=None, execution="finished", limits=None):
    return {
        "check_id": check_id, "level": LEVELS[check_id], "status": status,
        "execution": execution, "evidence": evidence, "limits": limits,
    }


def _same_register(expected, observed):
    reference = {name: (x, y) for name, x, y in expected}
    candidate = {name: (x, y) for name, x, y in observed}
    if reference.keys() != candidate.keys():
        return _difference("sites.ids", sorted(reference), sorted(candidate))
    for name, position in reference.items():
        if any(not _close(a, b) for a, b in zip(position, candidate[name])):
            return _difference(f"sites.{name}.position_um", position, candidate[name], [ABS_TOL, REL_TOL])
    return None


def _commands_difference(expected, observed, path, compare_inactive_phase):
    for index, field in ((1, "omega_rad_us"), (2, "detuning_rad_us")):
        if not _close(expected[index], observed[index]):
            return _difference(f"{path}.{field}", expected[index], observed[index], [ABS_TOL, REL_TOL])
    if (compare_inactive_phase or expected[1] > 0 or observed[1] > 0) and not _phase_close(expected[3], observed[3]):
        return _difference(f"{path}.phase_rad", expected[3], observed[3], PHASE_TOL)
    return None


def _declaration_difference(reference, declared):
    difference = _same_register(reference.sites, declared.sites)
    if difference:
        return difference
    for name in ("c6_ang", "rydberg_level", "observable"):
        expected, observed = getattr(reference, name), getattr(declared, name)
        if name == "c6_ang":
            agrees = _close(expected, observed)
        else:
            agrees = expected == observed
        if not agrees:
            if name == "observable":
                expected, observed = asdict(expected), asdict(observed)
            return _difference(f"declaration.{name}", expected, observed)
    if len(reference.segments) != len(declared.segments):
        return _difference("declaration.segment_count", len(reference.segments), len(declared.segments))
    for index, (expected, observed) in enumerate(zip(reference.segments, declared.segments)):
        path = f"declaration.controls[{index}]"
        if expected[0] != observed[0]:
            return _difference(f"{path}.duration_ns", expected[0], observed[0], 0)
        difference = _commands_difference(expected, observed, path, compare_inactive_phase=True)
        if difference:
            return difference
    return None


def _effective_difference(reference, effective):
    difference = _same_register(reference.sites, effective.sites)
    if difference:
        return difference
    for name, expected, observed in (
        ("measurement", BASIS, effective.measurement),
        ("channel", CHANNEL, effective.channel),
        ("rydberg_level", reference.rydberg_level, effective.rydberg_level),
    ):
        if expected != observed:
            return _difference(f"effective.{name}", expected, observed)
    if not _close(reference.c6_ang, effective.interaction_coeff):
        return _difference("effective.c6_ang", reference.c6_ang, effective.interaction_coeff, [ABS_TOL, REL_TOL])
    durations = tuple(segment[0] for segment in reference.segments)
    boundaries = []
    start = 0
    for duration in durations:
        boundaries.append((start, start + duration))
        start += duration
    if start != effective.duration_ns:
        return _difference("effective.duration_ns", start, effective.duration_ns, 0)
    if tuple(boundaries) != effective.timeline:
        return _difference("effective.pulse_boundaries_ns", boundaries, effective.timeline, 0)
    if durations != effective.requested_durations_ns:
        return _difference("artifact.pulse_durations_ns", durations, effective.requested_durations_ns, 0)
    if sum(segment[0] for segment in effective.segments) != start:
        raise RuntimeError("SDK sample run lengths do not cover the extracted timeline")

    # Compare the overlap partition. Identical adjacent samples may be compressed.
    index = 0
    actual_end = effective.segments[0][0]
    for expected, (t, end) in zip(reference.segments, boundaries):
        while t < end:
            observed = effective.segments[index]
            difference = _commands_difference(expected, observed, f"effective.samples[{t}ns]", False)
            if difference:
                return difference
            t = min(end, actual_end)
            if t == actual_end and t < effective.duration_ns:
                index += 1
                actual_end += effective.segments[index][0]
    return None


def _device_difference(reference):
    if reference.rydberg_level != RYDBERG_LEVEL or not _close(reference.c6_ang, C6_ANG):
        return _difference(
            "device.rydberg_level_and_c6_ang", [RYDBERG_LEVEL, C6_ANG],
            [reference.rydberg_level, reference.c6_ang],
        )
    for name, x, y in reference.sites:
        radius = math.hypot(x, y)
        if radius > 38:
            return _difference(f"device.{name}.radius_um", "<=38", radius if math.isfinite(radius) else [x, y])
    for (a, x, y), (b, u, v) in combinations(reference.sites, 2):
        distance = math.hypot(x - u, y - v)
        if distance < 5:
            return _difference(f"device.{a}:{b}.distance_um", ">=5", distance)
    for index, (duration, omega, delta, _) in enumerate(reference.segments):
        if duration < 16 or duration % 4:
            return _difference(f"device.controls[{index}].duration_ns", "4 ns ticks, >=16", duration)
        if omega > 4 * math.pi + ABS_TOL or abs(delta) > 40 * math.pi + ABS_TOL:
            return _difference(
                f"device.controls[{index}].bounds_rad_us", ["omega<=4pi", "|delta|<=40pi"], [omega, delta],
                ABS_TOL,
            )
    return None


def _read_check(checks, check_id, reader, reference=False):
    try:
        value = reader()
    except SourceMismatch as error:
        checks.append(_check(check_id, "FAIL", {"reason": str(error)}))
    except UnresolvedContract as error:
        checks.append(_check(check_id, "UNKNOWN", {"reason": str(error)}))
    except InvalidData as error:
        checks.append(_check(check_id, "UNKNOWN" if reference else "FAIL", {"reason": str(error)}))
    else:
        checks.append(_check(check_id, "PASS"))
        return value
    return None


def _difference_check(check_id, difference, limits=None):
    return _check(check_id, "FAIL" if difference else "PASS", difference, limits=limits)


def _inspect(checks, sequence):
    try:
        from .rydberg_sdk import InvalidSequence, UnsupportedArtifact, inspect_sequence
    except ImportError as error:
        checks.append(_check("sdk.extraction", "UNKNOWN", {"reason": str(error)}, "missing_dependency"))
        return None

    try:
        effective = inspect_sequence(sequence)
    except UnsupportedArtifact as error:
        checks.append(_check("sdk.extraction", "UNKNOWN", {"reason": str(error)}))
    except InvalidSequence as error:
        checks.append(_check("sdk.extraction", "FAIL", {"reason": str(error)}))
    except ImportError as error:
        checks.append(_check("sdk.extraction", "UNKNOWN", {"reason": str(error)}, "missing_dependency"))
    except (ValueError, TypeError, RuntimeError, ArithmeticError, IndexError, KeyError) as error:
        checks.append(_check("sdk.extraction", "UNKNOWN", {"reason": f"{type(error).__name__}: {error}"}, "error"))
    else:
        checks.append(_check("sdk.extraction", "PASS", {
            "pulser_version": effective.pulser_version, "modulation": False,
            "duration_ns": effective.duration_ns, "warnings": effective.warnings,
        }))
        return effective
    return None


def _dynamics_checks(checks, reference, effective):
    try:
        from .rydberg_dynamics import compare_dynamics
        metrics = compare_dynamics(
            reference.sites, reference.segments, effective.sites, effective.segments,
            reference.c6_ang, effective.interaction_coeff, reference.observable.kind, reference.observable.sites,
        )
        keys = (
            "hermiticity_relative_error", "operator_relative_error", "norm_error",
            "state_error", "probability_error", "observable_error",
        )
        if any(not math.isfinite(metrics[key]) or metrics[key] < 0 for key in keys):
            raise ArithmeticError("a required residual is invalid")
    except ImportError as error:
        checks.append(_check("math.hamiltonian", "UNKNOWN", {"reason": str(error)}, "missing_dependency"))
        return None
    except (ValueError, TypeError, RuntimeError, ArithmeticError, IndexError, KeyError) as error:
        checks.append(_check("math.hamiltonian", "UNKNOWN", {"reason": f"{type(error).__name__}: {error}"}, "error"))
        return None

    math_limits = {"hermiticity_relative_error": HERMITICITY_TOL, "operator_relative_error": OPERATOR_TOL}
    state_limits = {key: DYNAMICS_TOL for key in keys[2:]}
    for check_id, limits in (("math.hamiltonian", math_limits), ("simulation.ideal", state_limits)):
        residuals = {key: metrics[key] for key in limits}
        exceeds = any(value > limits[key] for key, value in residuals.items())
        checks.append(_check(
            check_id, "UNKNOWN" if exceeds else "PASS",
            {"residuals": residuals, "tolerances": limits,
             "reason": "numerical disagreement" if exceeds else "within development tolerances"},
            limits="ideal sampled commands with zero-order hold; observable from the reference contract",
        ))
    return metrics


def verify(source: bytes, contract: bytes, declaration: bytes, sequence: bytes, observable: bytes):
    """Return a scoped, fail-closed report. Inputs remain immutable."""
    inputs = {
        "source": source, "contract": contract, "declaration": declaration,
        "sequence": sequence, "observable": observable,
    }
    checks = []
    reference = _read_check(
        checks, "reference.structure", lambda: load_contract(contract, source), reference=True
    )
    declared = _read_check(checks, "declaration.structure", lambda: load_declaration(declaration))
    execution = None
    if declared is not None:
        execution = _read_check(
            checks, "observable.structure", lambda: load_observable(observable, declared.sites)
        )
    if reference is not None and declared is not None:
        checks.append(_difference_check("declaration.fidelity", _declaration_difference(reference, declared)))
    if reference is not None and execution is not None:
        difference = None
        if reference.observable != execution:
            difference = _difference(
                "observable.execution", asdict(reference.observable), asdict(execution)
            )
        checks.append(_difference_check("observable.execution", difference))
    effective = metrics = None
    if reference is not None and declared is not None and execution is not None:
        effective = _inspect(checks, sequence)
    device_difference = None
    if reference is not None:
        device_difference = _device_difference(reference)
        if device_difference or effective is not None:
            checks.append(_difference_check(
                "device.local", device_difference, "local AnalogDevice only; no backend or calibration check"
            ))
    if effective is not None:
        try:
            difference = _effective_difference(reference, effective)
        except (ValueError, TypeError, RuntimeError, ArithmeticError, IndexError, KeyError) as error:
            checks.append(_check("sequence.fidelity", "UNKNOWN", {"reason": str(error)}, "error"))
        else:
            checks.append(_difference_check("sequence.fidelity", difference))
            if difference is None and device_difference is None:
                metrics = _dynamics_checks(checks, reference, effective)
    checks.append(_check("qpu", "NOT_APPLICABLE", execution="not_run", limits="disabled"))
    executed = {check["check_id"]: check for check in checks}
    ordered = [
        executed.get(check_id) or _check(check_id, "UNKNOWN", execution="not_run")
        for check_id in LEVELS
    ]
    required = [check for check in ordered if check["level"] != "L7"]
    if any(check["status"] == "FAIL" for check in required):
        verdict = "REJECT"
    elif all(check["status"] == "PASS" for check in required):
        verdict = "ACCEPT_WITHIN_SCOPE"
    else:
        verdict = "ABSTAIN"
    repairable = (
        execution is not None and reference is not None and execution != reference.observable
        and all(check["status"] == "PASS" for check in required if check["check_id"] != "observable.execution")
    )
    return {
        "schema_version": SCHEMA, "profile": PROFILE, "verdict": verdict,
        "inputs_sha256": {key: sha256(value) for key, value in inputs.items()},
        "observable_evaluator": "quantage.observable/1",
        "observable_evaluator_sources_sha256": {
            name: sha256(Path(__file__).with_name(name).read_bytes())
            for name in ("rydberg_contract.py", "rydberg_dynamics.py")
            if Path(__file__).with_name(name).is_file()
        },
        "checks": ordered, "effective_sequence": asdict(effective) if effective is not None else None,
        "metrics": metrics, "repairable_observable": repairable,
        "scope": "supplied contract and digested artifact; ideal closed dynamics and local Device",
    }


def repair_observable_once(source, contract, declaration, sequence, observable):
    """Propose one separate observable artifact only after a localized, clean diagnostic."""
    before = verify(source, contract, declaration, sequence, observable)
    if not before["repairable_observable"]:
        return before, None
    revised = observable_bytes(load_contract(contract, source).observable)
    if sha256(revised) == before["inputs_sha256"]["observable"]:
        return before, None
    after = verify(source, contract, declaration, sequence, revised)
    return before, (revised, after)


def _read_file(path):
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as handle:
        if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
            raise ValueError(f"expected a regular file: {path}")
        content = handle.read(MAX_BYTES + 1)
    if len(content) > MAX_BYTES:
        raise ValueError(f"file exceeds profile byte limit: {path}")
    return content


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "contract", "declaration", "sequence", "observable"):
        parser.add_argument(f"--{name}", required=True, type=Path)
    parser.add_argument("--repair-dir", type=Path, help="fresh path for a revised observable, if available")
    arguments = parser.parse_args(argv)
    names = ("source", "contract", "declaration", "sequence", "observable")
    try:
        inputs = tuple(_read_file(getattr(arguments, name)) for name in names)
        if arguments.repair_dir is None:
            report = verify(*inputs)
        else:
            report, change = repair_observable_once(*inputs)
            if change is not None:
                payload, revised_report = change
                arguments.repair_dir.mkdir()
                (arguments.repair_dir / "observable.json").write_bytes(payload)
                (arguments.repair_dir / "report.json").write_text(
                    json.dumps(revised_report, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
                )
                report["repair"] = {
                    "attempts": 1, "revised_verdict": revised_report["verdict"],
                    "revised_observable_sha256": sha256(payload),
                }
    except (OSError, ValueError) as error:
        report = {
            "schema_version": SCHEMA, "profile": PROFILE, "verdict": "ABSTAIN",
            "execution": "error", "reason": str(error),
        }
    print(json.dumps(report, ensure_ascii=False, allow_nan=False, indent=2))
    return {"ACCEPT_WITHIN_SCOPE": 0, "REJECT": 3, "ABSTAIN": 2}[report["verdict"]]


if __name__ == "__main__":
    raise SystemExit(main())
