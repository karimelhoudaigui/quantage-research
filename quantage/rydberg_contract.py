"""The data-only contract for the RYD-IDEAL-1 development profile."""

from dataclasses import dataclass
from decimal import Decimal, DecimalException
import hashlib
import json
import math
import re

SCHEMA = "p2-ryd/1"
PROFILE = "RYD-IDEAL-1"
BASIS = "ground-rydberg"
DEVICE = "AnalogDevice"
CHANNEL = "rydberg_global"
PULSER_VERSION = "1.9.0"
C6_ANG = 865723.02
RYDBERG_LEVEL = 60
MAX_BYTES = 256 * 1024
MAX_DURATION_NS = 6000
MAX_SEGMENTS = 16
FIELDS = ("sites", "initial_state", "controls", "device", "measurement", "observable")
IDENTIFIER = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,31}")


class InvalidData(ValueError):
    """The input makes a structurally invalid claim."""


class UnresolvedContract(ValueError):
    """The available evidence does not determine a supported contract."""


class SourceMismatch(InvalidData):
    """The source bytes contradict the recorded digest."""


@dataclass(frozen=True)
class Observable:
    kind: str
    sites: tuple[str, ...]


@dataclass(frozen=True)
class Specification:
    sites: tuple[tuple[str, float, float], ...]
    segments: tuple[tuple[int, float, float, float], ...]
    c6_ang: float
    rydberg_level: int
    observable: Observable


def sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def keys(data, required, path):
    if not isinstance(data, dict):
        raise InvalidData(f"{path}: expected an object")
    missing = set(required) - data.keys()
    unknown = data.keys() - set(required)
    if missing or unknown:
        raise InvalidData(f"{path}: missing={sorted(missing)}, unexpected={sorted(unknown)}")
    return data


def decode_json(content: bytes):
    """Parse a bounded closed JSON envelope without accepting duplicate keys."""
    if len(content) > MAX_BYTES:
        raise UnresolvedContract("JSON exceeds the 256 KiB profile limit")

    def object_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise InvalidData(f"duplicate key: {key!r}")
            result[key] = value
        return result

    def nonfinite(value):
        raise InvalidData(f"non-finite JSON literal: {value}")

    def parse_number(token, convert):
        if len(token) > 64:
            raise InvalidData("JSON number exceeds 64 characters")
        return convert(token)

    try:
        value = json.loads(
            content.decode("utf-8"),
            object_pairs_hook=object_pairs,
            parse_constant=nonfinite,
            parse_float=lambda token: parse_number(token, Decimal),
            parse_int=lambda token: parse_number(token, int),
        )
    except (ValueError, RecursionError, DecimalException) as error:
        raise InvalidData(f"invalid UTF-8 JSON: {error}") from error

    pending = [(value, 0)]
    count = 0
    while pending:
        node, depth = pending.pop()
        count += 1
        if depth > 24 or count > 10_000:
            raise UnresolvedContract("JSON nesting or node count exceeds the profile limit")
        if isinstance(node, dict):
            pending.extend((item, depth + 1) for item in node.values())
            pending.extend((item, depth + 1) for item in node)
        elif isinstance(node, list):
            pending.extend((item, depth + 1) for item in node)
        elif isinstance(node, str):
            try:
                size = len(node.encode("utf-8"))
            except UnicodeEncodeError as error:
                raise InvalidData("JSON contains an unpaired Unicode surrogate") from error
            if size > 256:
                raise UnresolvedContract("JSON string exceeds the profile limit")
        elif isinstance(node, Decimal) and not node.is_finite():
            raise InvalidData("numeric value is non-finite")
    return value


def _number(value, path):
    if type(value) not in (int, float, Decimal):
        raise InvalidData(f"{path}: expected a real number")
    try:
        result = float(value)
    except OverflowError as error:
        raise InvalidData(f"{path}: outside the finite numeric range") from error
    if not math.isfinite(result):
        raise InvalidData(f"{path}: expected a finite number")
    return result


def _quantity(data, conversions, path):
    data = keys(data, ("value", "unit"), path)
    unit = data["unit"]
    if not isinstance(unit, str) or unit not in conversions:
        raise UnresolvedContract(f"{path}: unsupported unit {unit!r}")
    result = _number(data["value"], path) * conversions[unit]
    if not math.isfinite(result):
        raise InvalidData(f"{path}: converted value is non-finite")
    return result


def _site(data):
    data = keys(data, ("id", "x", "y", "unit"), "site")
    site_id = data["id"]
    if not isinstance(site_id, str) or not IDENTIFIER.fullmatch(site_id):
        raise InvalidData("site ID must be an ASCII identifier of at most 32 characters")
    if data["unit"] != "um":
        raise UnresolvedContract("only explicit micrometre coordinates are supported")
    return site_id, _number(data["x"], f"{site_id}.x"), _number(data["y"], f"{site_id}.y")


def _segment(data):
    data = keys(data, ("duration", "omega", "detuning", "phase"), "segment")
    duration = keys(data["duration"], ("value", "unit"), "duration")
    if duration["unit"] not in ("ns", "us"):
        raise UnresolvedContract(f"duration: unsupported unit {duration['unit']!r}")
    units_per_ns = 1000 if duration["unit"] == "us" else 1
    raw = duration["value"]
    if not 0 < _number(raw, "duration") * units_per_ns <= MAX_DURATION_NS:
        raise InvalidData("segment duration outside (0, 6000] ns")
    numerator, denominator = Decimal(raw).as_integer_ratio()
    nanoseconds, remainder = divmod(numerator * units_per_ns, denominator)
    if remainder or not 0 < nanoseconds <= MAX_DURATION_NS:
        raise InvalidData("segment duration does not represent a positive integral ns count")
    angular = {"rad/us": 1.0, "MHz": math.tau}
    omega = _quantity(data["omega"], angular, "omega")
    detuning = _quantity(data["detuning"], angular, "detuning")
    phase = _quantity(data["phase"], {"rad": 1.0}, "phase")
    if omega < 0:
        raise InvalidData("omega must be non-negative")
    return nanoseconds, omega, detuning, math.remainder(phase, math.tau)


def parse_observable(data, site_ids) -> Observable:
    data = keys(data, ("kind", "sites"), "observable")
    kind, ids = data["kind"], data["sites"]
    cardinalities = {"site_population": 1, "mean_density": 0, "pair_coexcitation": 2}
    if not isinstance(kind, str) or kind not in cardinalities:
        raise UnresolvedContract(f"observable {kind!r} is outside the declarative profile")
    if not isinstance(ids, list) or len(ids) != cardinalities[kind]:
        raise InvalidData(f"observable {kind!r} has the wrong number of site IDs")
    if any(not isinstance(item, str) or item not in site_ids for item in ids):
        raise InvalidData("observable references a site absent from the register")
    if len(set(ids)) != len(ids):
        raise InvalidData("observable site IDs must be distinct")
    return Observable(kind, tuple(sorted(ids)))


def _specification(data) -> Specification:
    data = keys(data, FIELDS, "specification")
    sites, segments = data["sites"], data["controls"]
    if (
        not isinstance(sites, list)
        or not 1 <= len(sites) <= 4
        or not isinstance(segments, list)
        or not 1 <= len(segments) <= MAX_SEGMENTS
    ):
        raise UnresolvedContract("profile supports 1–4 sites and 1–16 segments")
    register = tuple(_site(item) for item in sites)
    ids = {site[0] for site in register}
    if len(ids) != len(register):
        raise InvalidData("register contains duplicate site IDs")
    controls = tuple(_segment(item) for item in segments)
    if sum(segment[0] for segment in controls) > MAX_DURATION_NS:
        raise InvalidData("sequence duration exceeds 6000 ns")
    if data["initial_state"] != "all_ground" or data["measurement"] != BASIS:
        raise UnresolvedContract("initial state or measurement outside the ground-rydberg profile")
    device = keys(data["device"], ("name", "c6", "rydberg_level", "channel"), "device")
    if device["name"] != DEVICE or device["channel"] != CHANNEL:
        raise UnresolvedContract("unsupported device or channel")
    if type(device["rydberg_level"]) is not int:
        raise InvalidData("device.rydberg_level must be an integer")
    c6 = _quantity(device["c6"], {"rad um^6/us": 1.0}, "device.c6")
    return Specification(
        register, controls, c6, device["rydberg_level"], parse_observable(data["observable"], ids)
    )


def _check_version(data):
    if data["schema_version"] != SCHEMA or data["profile"] != PROFILE:
        raise UnresolvedContract("unsupported schema version or profile")


def load_contract(raw: bytes, source: bytes) -> Specification:
    data = keys(
        decode_json(raw),
        ("schema_version", "profile", "source_sha256", "unresolved_questions", "provenance", "specification"),
        "reference_contract",
    )
    _check_version(data)
    if data["source_sha256"] != sha256(source):
        raise SourceMismatch("source bytes differ from the contract's recorded SHA-256")
    unresolved = data["unresolved_questions"]
    if not isinstance(unresolved, list) or any(not isinstance(item, str) for item in unresolved):
        raise InvalidData("unresolved_questions must be a list of strings")
    if unresolved:
        raise UnresolvedContract("unresolved questions: " + "; ".join(unresolved))
    provenance = keys(data["provenance"], FIELDS, "provenance")
    for field, entry in provenance.items():
        entry = keys(entry, ("status", "basis"), f"provenance.{field}")
        status, basis = entry["status"], entry["basis"]
        if status == "unknown":
            raise UnresolvedContract(f"unknown provenance for {field}")
        if (
            status not in ("explicit", "inferred_with_justification", "chosen_with_agreement")
            or not isinstance(basis, str)
            or not basis.strip()
        ):
            raise InvalidData(f"invalid provenance for {field}")
    return _specification(data["specification"])


def load_declaration(raw: bytes) -> Specification:
    data = keys(decode_json(raw), ("schema_version", "profile", "generator", "specification"), "candidate")
    _check_version(data)
    generator = keys(data["generator"], ("name", "version"), "generator")
    if any(not isinstance(value, str) or not value.strip() for value in generator.values()):
        raise InvalidData("generator name/version must be explicit nonempty strings")
    return _specification(data["specification"])


def load_observable(raw: bytes, sites) -> Observable:
    data = keys(decode_json(raw), ("schema_version", "profile", "evaluator", "observable"), "execution")
    _check_version(data)
    if data["evaluator"] != "quantage.observable/1":
        raise UnresolvedContract("opaque or unsupported observable execution")
    return parse_observable(data["observable"], {site[0] for site in sites})


def observable_bytes(observable: Observable) -> bytes:
    return json.dumps({
        "schema_version": SCHEMA,
        "profile": PROFILE,
        "evaluator": "quantage.observable/1",
        "observable": {"kind": observable.kind, "sites": list(observable.sites)},
    }, sort_keys=True, separators=(",", ":")).encode("utf-8")


def estimate_from_counts(observable: Observable, site_order, counts):
    """Compute the exact estimator as a Fraction on validated site-ordered counts."""
    from fractions import Fraction

    site_count = len(site_order)
    if not 1 <= site_count <= 4 or len(set(site_order)) != site_count:
        raise InvalidData("invalid site order")
    observable = parse_observable(
        {"kind": observable.kind, "sites": list(observable.sites)}, set(site_order)
    )
    indices = tuple(site_order.index(site) for site in observable.sites)
    denominator = site_count if observable.kind == "mean_density" else 1
    mass = numerator = 0
    for bits, count in counts.items():
        if (
            not isinstance(bits, str)
            or len(bits) != site_count
            or any(bit not in "01" for bit in bits)
            or type(count) is not int
            or count < 0
        ):
            raise InvalidData("invalid bitstring or count")
        outcome = bits.count("1") if observable.kind == "mean_density" else int(
            all(bits[index] == "1" for index in indices)
        )
        mass += count
        numerator += count * outcome
    if mass == 0:
        raise InvalidData("counts have zero total mass")
    return Fraction(numerator, mass * denominator)
