"""Execute the preregistered deterministic RYD-IDEAL-1 development fixtures."""

import argparse
from copy import deepcopy
from importlib import metadata
import json
import math
from pathlib import Path
import resource
import sys
import time
from unittest.mock import patch

from quantage.rydberg_contract import (
    C6_ANG, FIELDS, PROFILE, SCHEMA, load_declaration, observable_bytes, sha256,
)
from quantage.rydberg_sdk import compile_sequence
from quantage.rydberg_verify import repair_observable_once, verify


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


def quantity(value, unit):
    return {"value": value, "unit": unit}


def specification(sites, pulses, observable):
    return {
        "sites": [{"id": name, "x": x, "y": y, "unit": "um"} for name, x, y in sites],
        "controls": [
            {
                "duration": quantity(t, "ns"), "omega": quantity(omega, "rad/us"),
                "detuning": quantity(delta, "rad/us"), "phase": quantity(phase, "rad"),
            }
            for t, omega, delta, phase in pulses
        ],
        "initial_state": "all_ground",
        "measurement": "ground-rydberg",
        "device": {
            "name": "AnalogDevice", "channel": "rydberg_global", "rydberg_level": 60,
            "c6": quantity(C6_ANG, "rad um^6/us"),
        },
        "observable": observable,
    }


def declare(spec):
    return encoded({
        "schema_version": SCHEMA, "profile": PROFILE, "specification": spec,
        "generator": {"name": "deterministic development fixture", "version": "1"},
    })


def case(name, reference, expected, *, declaration=None, pulse_input=None, sequence=None,
         observable=None, unresolved=(), diagnostic=None, target=None, repair=False, fault=False):
    source = encoded({"case_id": name, "requested_profile": PROFILE, "requested_specification": reference})
    contract = encoded({
        "schema_version": SCHEMA, "profile": PROFILE, "source_sha256": sha256(source),
        "specification": reference, "unresolved_questions": list(unresolved),
        "provenance": {
            field: {"status": "explicit", "basis": f"requested_specification.{field}"}
            for field in FIELDS
        },
    })
    candidate = declare(reference if declaration is None else declaration)
    if sequence is None:
        physical = load_declaration(declare(reference) if pulse_input is None else declare(pulse_input))
        sequence = compile_sequence(physical.sites, physical.segments)
    if observable is None:
        observable = observable_bytes(load_declaration(declare(reference)).observable)
    return {
        "id": name, "inputs": (source, contract, candidate, sequence, observable),
        "expected": expected, "diagnostic": diagnostic, "analytic_target": target,
        "repair": repair, "mocked_fault": fault,
    }


def development_cases():
    ok, reject, abstain = "ACCEPT_WITHIN_SCOPE", "REJECT", "ABSTAIN"
    mono = (("zeta", 0, 0),)
    triangle = mono + (("alpha", 6, 0), ("mid", 2, 6))
    read_site = {"kind": "site_population", "sites": ["zeta"]}
    read_pair = {"kind": "pair_coexcitation", "sites": ["zeta", "mid"]}
    read_mean = {"kind": "mean_density", "sites": []}
    rabi = specification(mono, [(320, math.pi / 0.320, 0.0, 0.318)], read_site)
    yield case("rabi", rabi, ok, target=1.0)
    converted = deepcopy(rabi)
    converted["controls"][0]["duration"] = quantity(0.320, "us")
    converted["controls"][0]["omega"] = quantity(1 / (2 * 0.320), "MHz")
    yield case("explicit-units", converted, ok, declaration=rabi, target=1.0)

    omega = math.pi / (2 * 0.128)
    ramsey = specification(mono, [(128, omega, 0.0, 0.0), (128, 0.0, omega, 0.0),
                                  (128, omega, 0.0, math.pi / 2)], read_site)
    yield case("ramsey", ramsey, ok, target=1.0)
    conjugate = deepcopy(ramsey)
    conjugate["controls"][2]["phase"]["value"] *= -1
    yield case("phase-sign", ramsey, reject, pulse_input=conjugate, diagnostic="sequence.fidelity")
    inverse_detuning = deepcopy(ramsey)
    inverse_detuning["controls"][1]["detuning"]["value"] *= -1
    yield case("detuning-sign", ramsey, reject, pulse_input=inverse_detuning, diagnostic="sequence.fidelity")

    pair = specification(triangle, [(176, 2.1, -1.5, 0.37), (292, 3.2, 1.5, -0.9)], read_pair)
    yield case("asymmetric-pair", pair, ok)
    reordered = deepcopy(pair)
    reordered["sites"].reverse()
    yield case("register-permutation", pair, ok, declaration=reordered, pulse_input=reordered)
    ground = specification(triangle + (("extra", -5, 2),), [(128, 0.0, 3.0, 0.8)], read_mean)
    yield case("four-sites-ground", ground, ok, target=0.0)

    scaled_interactions = deepcopy(pair)
    scaled_interactions["device"]["c6"]["value"] /= math.tau
    yield case("double-c6-conversion", pair, reject, declaration=scaled_interactions, diagnostic="declaration.fidelity")
    scaled_omega = deepcopy(rabi)
    scaled_omega["controls"][0]["omega"]["value"] /= math.tau
    yield case("missing-angular-factor", rabi, reject, pulse_input=scaled_omega, diagnostic="sequence.fidelity")
    scaled_duration = deepcopy(rabi)
    scaled_duration["controls"][0]["duration"]["value"] /= 1000
    yield case("duration-factor-thousand", rabi, reject, declaration=scaled_duration, diagnostic="declaration.structure")

    aligned = specification(mono, [(100, 2.1, 0.0, 0.0)], read_site)
    unaligned = specification(mono, [(101, 2.1, 0.0, 0.0)], read_site)
    yield case("historical-clock-rounding", aligned, reject, pulse_input=unaligned, diagnostic="sequence.fidelity")
    buffered = json.loads(case("buffer-template", pair, ok)["inputs"][3])
    buffered["operations"][1]["protocol"] = "min-delay"
    yield case("phase-scheduling-buffer", pair, reject, sequence=encoded(buffered), diagnostic="sequence.fidelity")

    execution = {
        "schema_version": SCHEMA, "profile": PROFILE, "evaluator": "quantage.observable/1",
        "observable": {"kind": "pair_coexcitation", "sites": ["zeta", "alpha"]},
    }
    yield case("changed-pair", pair, reject, observable=encoded(execution), diagnostic="observable.execution", repair=True)
    execution["observable"] = {"kind": "total_population", "sites": []}
    yield case("total-instead-of-density", ground, abstain, observable=encoded(execution), diagnostic="observable.structure")
    yield case("unresolved-contract", rabi, abstain, unresolved=("Unité de commande non arbitrée.",),
               diagnostic="reference.structure")
    yield case("opaque-python", rabi, abstain, sequence=b"raise RuntimeError('this input must remain inert')\n",
               diagnostic="sdk.extraction")
    yield case("missing-control-execution", rabi, abstain, fault=True, diagnostic="sdk.extraction")


def _check_rss():
    observed = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    observed_bytes = observed if sys.platform == "darwin" else observed * 1024
    if observed_bytes > 1024 ** 3:
        raise RuntimeError(f"development worker exceeded the 1 GiB RSS budget: {observed_bytes}")
    return observed_bytes


def _native_sanity(sequences):
    import numpy as np
    from pulser import Sequence
    from pulser_simulation import QutipEmulator

    results = []
    for name, payload, target in sequences:
        _check_rss()
        started = time.perf_counter()
        try:
            sequence = Sequence.from_abstract_repr(payload.decode("utf-8"))
            emulator = QutipEmulator.from_sequence(
                sequence, sampling_rate=1.0, evaluation_times="Minimal", with_modulation=False,
            )
            state = emulator.run(atol=1e-10, rtol=1e-10, max_step=0.001).get_final_state(
                ignore_global_phase=False, normalize=False,
            ).full().ravel()
            probability = float(abs(state[0]) ** 2)  # single site: SDK order (r,g)
            if len(state) != 2 or not math.isfinite(probability):
                raise ArithmeticError("invalid native single-site state")
            results.append({
                "id": name, "status": "finished", "target": target, "population": probability,
                "absolute_error": abs(target - probability), "norm_error": abs(float(np.vdot(state, state).real) - 1),
                "duration_seconds": time.perf_counter() - started,
            })
        except (ValueError, TypeError, RuntimeError, ArithmeticError, ImportError) as error:
            results.append({"id": name, "status": "error", "reason": str(error)})
    return results


def run(output):
    started = time.perf_counter()
    _check_rss()
    # The provenance runner may create the output directory before launching the child.
    output.mkdir(parents=True, exist_ok=True)
    artifact_dir = output / "cases"
    artifact_dir.mkdir()
    reports, native, issues = [], [], []
    fixtures = list(development_cases())
    if len(fixtures) > 20 or len(fixtures) != len({row["id"] for row in fixtures}):
        raise ValueError("fixture budget or uniqueness violated")
    for fixture in fixtures:
        _check_rss()
        fixture = dict(fixture)
        inputs = fixture.pop("inputs")
        name = fixture["id"]
        target = fixture["analytic_target"]
        destination = artifact_dir / name
        destination.mkdir()
        for filename, data in zip(
            ("source.json", "contract.json", "declaration.json", "sequence.raw", "observable.json"), inputs
        ):
            (destination / filename).write_bytes(data)
        begin = time.perf_counter()
        change = None
        if fixture["repair"]:
            report, change = repair_observable_once(*inputs)
        elif fixture["mocked_fault"]:
            with patch("quantage.rydberg_sdk.inspect_sequence", side_effect=RuntimeError("fixture: interrupt extraction")):
                report = verify(*inputs)
        else:
            report = verify(*inputs)
        if report["verdict"] != fixture["expected"]:
            issues.append(f"{name}: expected {fixture['expected']}, got {report['verdict']}")
        if fixture["diagnostic"] and not any(
            item["check_id"] == fixture["diagnostic"]
            and item["execution"] != "not_run"
            and item["status"] == ("FAIL" if fixture["expected"] == "REJECT" else "UNKNOWN")
            for item in report["checks"]
        ):
            issues.append(f"{name}: missing {fixture['diagnostic']} witness")
        if target is not None:
            observed = (report["metrics"] or {}).get("reference_observable")
            if observed is None or abs(observed - target) > 1e-8:
                issues.append(f"{name}: analytic target {target} vs {observed}")
        if name in ("rabi", "ramsey"):
            native.append((name, inputs[3], target))
        if fixture["repair"]:
            if change is None or change[1]["verdict"] != "ACCEPT_WITHIN_SCOPE":
                issues.append(f"{name}: expected successful isolated observable repair")
            if change is not None:
                revised, after = change
                (destination / "repaired-observable.json").write_bytes(revised)
                fixture["revised_report"] = after
        fixture["report"] = report
        fixture["duration_seconds"] = time.perf_counter() - begin
        reports.append(fixture)

    by_name = {row["id"]: row for row in reports}
    ordinary = by_name["asymmetric-pair"]["report"]["metrics"]
    permuted = by_name["register-permutation"]["report"]["metrics"]
    if not ordinary or not permuted or abs(ordinary["effective_observable"] - permuted["effective_observable"]) > 1e-8:
        issues.append("registered permutation must conserve the coexcitation")
    distinct_pair = None
    if ordinary:
        values = ordinary["reference_probabilities"]
        distinct_pair = {
            "zeta_mid": ordinary["reference_observable"],
            "zeta_alpha": sum(p for bits, p in enumerate(values) if bits & 0b110 == 0b110),
        }
        if abs(distinct_pair["zeta_mid"] - distinct_pair["zeta_alpha"]) <= 1e-8:
            issues.append("pair replacement must change the value on the fixture")
    native_report = _native_sanity(native)
    peak_rss_bytes = _check_rss()
    (output / "reports.json").write_bytes(encoded({
        "scope": "deterministic development qualification",
        "versions": {
            name: metadata.version(name) for name in ("pulser-core", "pulser-simulation", "numpy", "scipy", "qutip")
        },
        "shots": 0, "qpu_jobs": 0, "inference_calls": 0,
        "results": reports, "pair_discrimination": distinct_pair,
        "native_no_modulation_diagnostic": {
            "sampling_rate": 1.0, "rtol": 1e-10, "atol": 1e-10, "max_step_us": 0.001,
            "results": native_report,
        },
        "self_rss_limit_bytes": 1024 ** 3, "max_rss_bytes": peak_rss_bytes,
        "issues": issues, "duration_seconds": time.perf_counter() - started,
    }))
    print(f"{len(fixtures)} development fixtures, {len(issues)} assertion deviations.")
    return int(bool(issues))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    return run(parser.parse_args().output)


if __name__ == "__main__":
    raise SystemExit(main())
