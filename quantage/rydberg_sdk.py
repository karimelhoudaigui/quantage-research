"""Inspect bounded Pulser 1.9 JSON exports in the ideal global Rydberg profile."""

from __future__ import annotations

import hashlib
import itertools
import json
import math
import warnings
from dataclasses import dataclass


PULSER_VERSION = "1.9.0"
CHANNEL = "rydberg_global"
BASIS = "ground-rydberg"
MAX_BYTES = 256 * 1024
MAX_DURATION_NS = 6000
MAX_PULSES = 16
MAX_ATOMS = 4
MAX_LAYOUT_TRAPS = 256

Site = tuple[str, float, float]
Segment = tuple[int, float, float, float]

_REQUIRED_KEYS = {
    "version", "name", "device", "register", "channels", "variables",
    "operations", "measurement", "pulser_version",
}
_PULSE_KEYS = {
    "op", "channel", "protocol", "amplitude", "detuning", "phase",
    "post_phase_shift",
}
_PROTOCOLS = {"min-delay", "no-delay", "wait-for-all"}


class UnsupportedArtifact(ValueError):
    """The artifact lies outside the profile or the resource envelope."""


class InvalidSequence(ValueError):
    """The artifact has an identified structure or local Device violation."""


@dataclass(frozen=True)
class EffectiveSequence:
    sites: tuple[Site, ...]
    segments: tuple[Segment, ...]
    requested_durations_ns: tuple[int, ...]
    timeline: tuple[tuple[int, int], ...]
    duration_ns: int
    measurement: str | None
    interaction_coeff: float
    rydberg_level: int
    pulser_version: str
    warnings: tuple[str, ...]
    channel: str
    basis: str
    device_sha256: str
    sdk_limits: dict[str, bool | float | int | None]


def _unique_pairs(pairs):
    parsed = {}
    for key, value in pairs:
        if key in parsed:
            raise InvalidSequence(f"duplicate JSON key: {key!r}")
        parsed[key] = value
    return parsed


def _reject_constant(value):
    raise InvalidSequence(f"non-finite JSON number: {value}")


def _check_nesting(text: str) -> None:
    depth = 0
    quoted = escaped = False
    for char in text:
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
        elif char in "[{":
            depth += 1
            if depth > 24:
                raise UnsupportedArtifact("JSON nesting exceeds 24 levels")
        elif char in "]}":
            depth -= 1
            if depth < 0:
                raise InvalidSequence("unbalanced JSON delimiters")


def _check_json_values(data) -> None:
    pending = [data]
    nodes = 0
    while pending:
        value = pending.pop()
        nodes += 1
        if nodes > 10000:
            raise UnsupportedArtifact("JSON tree exceeds 10000 nodes")
        if isinstance(value, dict):
            pending.extend(value.keys())
            pending.extend(value.values())
        elif isinstance(value, list):
            pending.extend(value)
        elif isinstance(value, str):
            try:
                size = len(value.encode("utf-8"))
            except UnicodeEncodeError as exc:
                raise InvalidSequence("JSON string has an invalid Unicode code point") from exc
            if size > 256:
                raise UnsupportedArtifact("JSON string exceeds 256 UTF-8 bytes")
        elif type(value) in (int, float):
            _number(value, "JSON number")


def _json_object(raw: bytes) -> tuple[str, dict]:
    if len(raw) > MAX_BYTES:
        raise UnsupportedArtifact("Pulser abstract JSON exceeds 256 KiB")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise UnsupportedArtifact("artifact is not a UTF-8 Pulser abstract JSON object") from exc
    if not text.lstrip().startswith("{"):
        raise UnsupportedArtifact("artifact is not a Pulser abstract JSON object")
    _check_nesting(text)
    try:
        data = json.loads(text, object_pairs_hook=_unique_pairs, parse_constant=_reject_constant)
    except InvalidSequence:
        raise
    except (ValueError, RecursionError) as exc:
        raise InvalidSequence(f"invalid Pulser JSON: {exc}") from exc
    _check_json_values(data)
    return text, data


def _number(value, label: str) -> float:
    if type(value) not in (int, float):
        raise InvalidSequence(f"{label} needs a numeric scalar")
    try:
        result = float(value)
    except OverflowError as exc:
        raise InvalidSequence(f"{label} exceeds finite floating-point range") from exc
    if not math.isfinite(result):
        raise InvalidSequence(f"{label} needs a finite value")
    return result


def _fixed_sites(register) -> tuple[Site, ...]:
    if not isinstance(register, list) or not register:
        raise InvalidSequence("register must be a non-empty list")
    if len(register) > MAX_ATOMS:
        raise UnsupportedArtifact("register exceeds the four-atom profile")
    sites = []
    names = set()
    for atom in register:
        if not isinstance(atom, dict) or set(atom) != {"name", "x", "y"}:
            raise UnsupportedArtifact("only a fixed 2D register is supported")
        name = atom["name"]
        if not isinstance(name, str) or not name or name in names:
            raise InvalidSequence("atom IDs must be unique non-empty strings")
        names.add(name)
        sites.append((name, _number(atom["x"], "x"), _number(atom["y"], "y")))
    return tuple(sites)


def _check_layout(layout) -> None:
    if not isinstance(layout, dict) or set(layout) - {"coordinates", "slug"}:
        raise UnsupportedArtifact("layout is outside the fixed 2D layout profile")
    coordinates = layout.get("coordinates")
    if not isinstance(coordinates, list) or not coordinates:
        raise InvalidSequence("layout needs a non-empty coordinates list")
    if len(coordinates) > MAX_LAYOUT_TRAPS:
        raise UnsupportedArtifact("layout exceeds 256 traps")
    if "slug" in layout and not isinstance(layout["slug"], str):
        raise InvalidSequence("layout slug must be a string")
    for xy in coordinates:
        if not isinstance(xy, list) or len(xy) != 2:
            raise UnsupportedArtifact("only 2D layout traps are supported")
        for coordinate in xy:
            _number(coordinate, "layout coordinate")


def _waveform_duration(waveform, label: str) -> int:
    if not isinstance(waveform, dict) or set(waveform) != {"kind", "duration", "value"}:
        raise UnsupportedArtifact(f"{label} needs a scalar constant waveform")
    if waveform["kind"] != "constant":
        raise UnsupportedArtifact(f"{label} waveform is not constant")
    if isinstance(waveform["duration"], (dict, list)) or isinstance(waveform["value"], (dict, list)):
        raise UnsupportedArtifact(f"{label} waveform is parameterized or vector-valued")
    duration = waveform["duration"]
    if type(duration) is not int or duration <= 0:
        raise InvalidSequence(f"{label} waveform duration needs a positive integer in ns")
    _number(waveform["value"], label)
    return duration


def _pulse_durations(operations, alias: str) -> tuple[int, ...]:
    if not isinstance(operations, list) or not operations:
        raise InvalidSequence("the sequence needs at least one pulse")
    if len(operations) > MAX_PULSES:
        raise UnsupportedArtifact("more than 16 operations")
    durations = []
    for operation in operations:
        if not isinstance(operation, dict):
            raise InvalidSequence("sequence operation must be a JSON object")
        if operation.get("op") != "pulse" or set(operation) != _PULSE_KEYS:
            raise UnsupportedArtifact("only standard pulses are supported")
        if operation["channel"] != alias:
            raise InvalidSequence("pulse targets an undeclared channel")
        protocol = operation["protocol"]
        if not isinstance(protocol, str) or protocol not in _PROTOCOLS:
            raise UnsupportedArtifact("unsupported scheduling protocol")
        if isinstance(operation["phase"], (dict, list)):
            raise UnsupportedArtifact("pulse phase is parameterized or vector-valued")
        _number(operation["phase"], "pulse phase")
        if _number(operation["post_phase_shift"], "post phase shift") != 0:
            raise UnsupportedArtifact("post-pulse phase shifts are outside the profile")
        duration = _waveform_duration(operation["amplitude"], "amplitude")
        if duration != _waveform_duration(operation["detuning"], "detuning"):
            raise InvalidSequence("amplitude and detuning durations differ")
        durations.append(duration)
    if sum(durations) > MAX_DURATION_NS:
        raise InvalidSequence("requested durations exceed the local Device limit of 6000 ns")
    return tuple(durations)


def _validate_envelope(data: dict) -> tuple[str, tuple[int, ...]]:
    if data.get("version") != "1" or data.get("pulser_version") != PULSER_VERSION:
        raise UnsupportedArtifact(f"expected abstract JSON version 1 from Pulser {PULSER_VERSION}")
    if set(data) - _REQUIRED_KEYS - {"layout", "metadata"}:
        raise UnsupportedArtifact("sequence uses fields outside the fixed-register profile")
    if _REQUIRED_KEYS - set(data):
        raise InvalidSequence("abstract sequence is missing required fields")
    if not isinstance(data["name"], str):
        raise InvalidSequence("sequence name must be a string")
    if data["variables"] != {}:
        raise UnsupportedArtifact("sequences with variables are outside the profile")
    _fixed_sites(data["register"])
    if "layout" in data:
        _check_layout(data["layout"])
    if data["measurement"] is not None and not isinstance(data["measurement"], str):
        raise InvalidSequence("measurement must be a named basis or null")
    channels = data["channels"]
    if not isinstance(channels, dict) or len(channels) != 1:
        raise UnsupportedArtifact("exactly one global Rydberg channel is supported")
    alias, channel_id = next(iter(channels.items()))
    if not alias or channel_id != CHANNEL:
        raise UnsupportedArtifact("only the global Rydberg device channel is supported")
    return alias, _pulse_durations(data["operations"], alias)


def _pulser():
    import pulser

    if pulser.__version__ != PULSER_VERSION:
        raise ImportError(f"Pulser {PULSER_VERSION} needed; found {pulser.__version__}")
    return pulser


def _canonical_json(data) -> bytes:
    return json.dumps(data, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()


def _device_digest(device) -> str:
    return hashlib.sha256(_canonical_json(json.loads(device.to_abstract_repr()))).hexdigest()


def _timeline(samples, durations, clock_period: int, total: int, targets: set[str]):
    # These starts and targets are public sampler data. Sampler slot ends may
    # include fall time, so use the 1.9 channel-clock adjustment for true ends.
    if len(samples.slots) != len(durations):
        raise RuntimeError("effective pulse count differs from the replayed operation count")
    intervals = []
    last_end = 0
    for slot, requested in zip(samples.slots, durations):
        start = int(slot.ti)
        rounded = ((requested + clock_period - 1) // clock_period) * clock_period
        end = start + rounded
        if start < last_end or end > total or slot.targets != targets:
            raise RuntimeError("inconsistent or non-global effective pulse timeline")
        intervals.append((start, end))
        last_end = end
    if last_end != total:
        raise RuntimeError("effective time after final pulse differs from SDK duration")
    return tuple(intervals)


def _sampled_segments(samples, total: int) -> tuple[Segment, ...]:
    amp, detuning, phase = (field.as_array(detach=True) for field in (samples.amp, samples.det, samples.phase))
    if any(array.shape != (total,) for array in (amp, detuning, phase)):
        raise RuntimeError("SDK sample arrays do not span the expected ideal time grid")

    def controls():
        for amplitude, delta, phi in zip(amp, detuning, phase):
            if not all(map(math.isfinite, (amplitude, delta, phi))):
                raise RuntimeError("non-finite SDK sample")
            yield float(amplitude), float(delta), float(phi) if amplitude else 0.0

    return tuple((sum(1 for _ in group), *values) for values, group in itertools.groupby(controls()))


def inspect_sequence(raw: bytes) -> EffectiveSequence:
    """Prevalidate the artifact as data, replay it, and sample ideal commands."""
    text, data = _json_object(raw)
    alias, requested = _validate_envelope(data)
    pulser = _pulser()
    from jsonschema import ValidationError as SchemaValidationError
    from pulser.devices import AnalogDevice
    from pulser.exceptions.base import PulserError
    from pulser.sampler import sample

    if not isinstance(data["device"], dict) or _canonical_json(data["device"]) != _canonical_json(
        json.loads(AnalogDevice.to_abstract_repr())
    ):
        raise UnsupportedArtifact("artifact Device does not match the pinned AnalogDevice")

    with warnings.catch_warnings(record=True) as replay_warnings:
        warnings.simplefilter("always")
        try:
            sequence = pulser.Sequence.from_abstract_repr(text)
        except SchemaValidationError as exc:
            path = "/".join(map(str, exc.absolute_path)) or "sequence"
            raise InvalidSequence(f"Pulser schema rejected {path} ({exc.validator})") from exc
        except (PulserError, ValueError) as exc:
            raise InvalidSequence(f"Pulser rejected the sequence: {str(exc)[:512]}") from exc
        duration = sequence.get_duration(include_fall_time=False)
        if not 0 < duration <= MAX_DURATION_NS:
            raise InvalidSequence("effective duration exceeds the 6000 ns profile")
        samples = sample(sequence, modulation=False, extended_duration=None).channel_samples[alias]

    device = sequence.device
    device_hash = _device_digest(device)
    if device_hash != _device_digest(AnalogDevice):
        raise RuntimeError("replayed Device changed relative to the pinned profile")
    register = sequence.get_register()
    qubits = register.qubits
    sites = tuple((site, *map(float, qubits[site])) for site in register.qubit_ids)
    channel = sequence.declared_channels[alias]
    if channel.addressing != "Global" or channel.basis != BASIS:
        raise RuntimeError("replayed channel is outside the pinned basis or addressing")
    timing = _timeline(samples, requested, channel.clock_period, duration, set(register.qubit_ids))
    return EffectiveSequence(
        sites=sites,
        segments=_sampled_segments(samples, duration),
        requested_durations_ns=requested,
        timeline=timing,
        duration_ns=duration,
        measurement=sequence.get_measurement_basis() if sequence.is_measured() else None,
        interaction_coeff=float(device.interaction_coeff),
        rydberg_level=device.rydberg_level,
        pulser_version=pulser.__version__,
        warnings=tuple(str(entry.message) for entry in replay_warnings),
        channel=CHANNEL,
        basis=channel.basis,
        device_sha256=device_hash,
        sdk_limits={
            "clock_period_ns": channel.clock_period,
            "min_duration_ns": channel.min_duration,
            "max_pulse_duration_ns": channel.max_duration,
            "max_sequence_duration_ns": device.max_sequence_duration,
            "max_amp_rad_us": channel.max_amp,
            "max_abs_detuning_rad_us": channel.max_abs_detuning,
            "min_atom_distance_um": device.min_atom_distance,
            "max_radial_distance_um": device.max_radial_distance,
            "requires_layout_for_qpu": device.requires_layout,
            "layout_present": register.layout is not None,
        },
    )


def compile_sequence(sites: tuple[Site, ...], segments: tuple[Segment, ...]) -> bytes:
    """Build a reference export from trusted canonical numeric inputs."""
    if not 1 <= len(sites) <= MAX_ATOMS or not 1 <= len(segments) <= MAX_PULSES:
        raise ValueError("reference compiler needs 1–4 sites and 1–16 pulses")
    durations = tuple(duration for duration, _, _, _ in segments)
    if any(type(time) is not int or time <= 0 for time in durations) or sum(durations) > MAX_DURATION_NS:
        raise ValueError("reference compiler needs positive integer ns durations totaling at most 6000 ns")
    coordinates = {site: (x, y) for site, x, y in sites}
    if len(coordinates) != len(sites):
        raise ValueError("reference compiler needs unique site IDs")
    pulser = _pulser()
    from pulser.devices import AnalogDevice

    sequence = pulser.Sequence(pulser.Register(coordinates), AnalogDevice)
    sequence.declare_channel("control", CHANNEL)
    for duration, amplitude, detuning, phase in segments:
        pulse = pulser.Pulse.ConstantPulse(duration, amplitude, detuning, phase)
        sequence.add(pulse, "control", protocol="no-delay")
    sequence.measure(BASIS)
    return sequence.to_abstract_repr().encode("utf-8")
