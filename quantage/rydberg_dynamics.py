"""Independent dense dynamics for the already-inspected RYD-IDEAL-1 profile."""

import cmath
from itertools import combinations
import math
from typing import Sequence

import numpy as np
from scipy.linalg import expm


Site = tuple[str, float, float]
Segment = tuple[int, float, float, float]


def _reference(sites, segments, c6, observable, observed_ids):
    """Evolve a basis of excitation bitstrings ordered g before r."""
    size = 1 << len(sites)
    masks = [1 << (len(sites) - 1 - i) for i in range(len(sites))]
    excitations = [tuple(bool(index & mask) for mask in masks) for index in range(size)]
    populations = np.array([sum(bits) for bits in excitations])
    interaction = np.zeros(size)
    for i, j in combinations(range(len(sites)), 2):
        _, xi, yi = sites[i]
        _, xj, yj = sites[j]
        coefficient = c6 / math.hypot(xi - xj, yi - yj) ** 6
        for index, bits in enumerate(excitations):
            if bits[i] and bits[j]:
                interaction[index] += coefficient

    raising = np.zeros((size, size))
    for index in range(size):
        for mask in masks:
            if not index & mask:
                raising[index | mask, index] = 1

    state = np.zeros(size, dtype=complex)
    state[0] = 1
    intervals = []
    end_ns = 0
    norm_error = 0.0
    for duration, omega, detuning, phase in segments:
        drive = omega / 2 * cmath.exp(1j * phase)
        matrix = np.diag(interaction - detuning * populations)
        matrix = matrix + drive * raising + drive.conjugate() * raising.T
        state = expm((-1j * duration / 1000) * matrix) @ state
        norm_error = max(norm_error, float(abs(np.vdot(state, state) - 1)))
        end_ns += duration
        intervals.append((end_ns, matrix))

    probabilities = np.abs(state) ** 2
    slots = {name: i for i, (name, _, _) in enumerate(sites)}
    if observable == "mean_density":
        value = probabilities @ populations / len(sites)
    else:
        weights = [all(bits[slots[name]] for name in observed_ids) for bits in excitations]
        value = probabilities @ weights
    return state, probabilities, float(value), intervals, norm_error


def _tensor_operator(operators, site_count):
    result = np.ones((1, 1), dtype=complex)
    for index in range(site_count):
        result = np.kron(result, operators.get(index, np.eye(2)))
    return result


def _effective(sites, segments, c6, observable, observed_ids):
    """Evolve the extracted sample holds with tensor factors ordered r before g."""
    site_count = len(sites)
    size = 1 << site_count
    projector = np.array([[1, 0], [0, 0]])
    pauli_x = np.array([[0, 1], [1, 0]])
    pauli_y = np.array([[0, -1j], [1j, 0]])
    local_number = [_tensor_operator({i: projector}, site_count) for i in range(site_count)]
    number = sum(local_number)
    drive_x = sum(_tensor_operator({i: pauli_x}, site_count) for i in range(site_count))
    drive_y = sum(_tensor_operator({i: pauli_y}, site_count) for i in range(site_count))

    coordinates = np.asarray([(x, y) for _, x, y in sites])
    interaction = np.zeros((size, size), dtype=complex)
    for i, j in combinations(range(site_count), 2):
        displacement = coordinates[i] - coordinates[j]
        squared_distance = float(displacement @ displacement)
        pair = _tensor_operator({i: projector, j: projector}, site_count)
        interaction += (c6 / squared_distance ** 3) * pair

    state = np.zeros(size, dtype=complex)
    state[-1] = 1
    intervals = []
    right_ns = 0
    norm_error = 0.0
    for duration, omega, detuning, phase in segments:
        matrix = interaction - detuning * number
        # In (r,g), cos(phase) X - sin(phase) Y has exp(+i phase) above the diagonal.
        matrix = matrix + (0.5 * omega * math.cos(phase)) * drive_x
        matrix = matrix - (0.5 * omega * math.sin(phase)) * drive_y
        eigenvalues, eigenvectors = np.linalg.eigh(matrix)
        phases = np.exp(-1j * eigenvalues * (1e-3 * duration))
        state = eigenvectors @ (phases * (eigenvectors.conj().T @ state))
        norm_error = max(norm_error, float(abs(np.vdot(state, state) - 1)))
        right_ns += duration
        intervals.append((right_ns, matrix))

    slots = {name: i for i, (name, _, _) in enumerate(sites)}
    if observable == "mean_density":
        operator = number / site_count
    elif observable == "site_population":
        operator = local_number[slots[observed_ids[0]]]
    else:
        i, j = (slots[name] for name in observed_ids)
        operator = _tensor_operator({i: projector, j: projector}, site_count)
    value = np.vdot(state, operator @ state).real
    probabilities = (state * state.conj()).real
    return state, probabilities, float(value), intervals, norm_error


def _effective_indices(reference_ids, effective_ids):
    """Map each reference excitation index to the effective tensor index."""
    width = len(reference_ids)
    reference_shifts = {name: width - 1 - i for i, name in enumerate(reference_ids)}
    indices = []
    for reference_index in range(1 << width):
        effective_index = 0
        for name in effective_ids:
            excitation = (reference_index >> reference_shifts[name]) & 1
            effective_index = (effective_index << 1) | (1 - excitation)
        indices.append(effective_index)
    return indices


def _relative_difference(actual, expected):
    """Use the induced infinity norm with a unit absolute floor."""
    scale = max(1.0, np.linalg.norm(expected, ord=np.inf))
    return float(np.linalg.norm(actual - expected, ord=np.inf) / scale)


def _operator_errors(reference, effective, permutation):
    operator_error = 0.0
    hermiticity_error = 0.0
    left = right = 0
    aligned_indices = np.ix_(permutation, permutation)
    while left < len(reference) and right < len(effective):
        reference_end, reference_matrix = reference[left]
        effective_end, effective_matrix = effective[right]
        aligned = effective_matrix[aligned_indices]
        operator_error = max(operator_error, _relative_difference(aligned, reference_matrix))
        hermiticity_error = max(
            hermiticity_error,
            _relative_difference(reference_matrix.conj().T, reference_matrix),
            _relative_difference(aligned.conj().T, aligned),
        )
        if reference_end <= effective_end:
            left += 1
        if effective_end <= reference_end:
            right += 1
    return operator_error, hermiticity_error


def compare_dynamics(
    reference_sites: Sequence[Site],
    reference_segments: Sequence[Segment],
    effective_sites: Sequence[Site],
    effective_segments: Sequence[Segment],
    reference_c6: float,
    effective_c6: float,
    observable_kind: str,
    observable_ids: Sequence[str],
) -> dict:
    """Compare ideal state and operator predictions on a shared time domain.

    The two paths consume canonical units. Effective segments describe constant
    holds of the extracted samples. Both final probability vectors use the
    contract's site and excitation-bit order. This layer reports residuals;
    the verifier sets their interpretation and tolerances.
    """
    reference_ids = tuple(name for name, _, _ in reference_sites)
    effective_ids = tuple(name for name, _, _ in effective_sites)
    if not 1 <= len(reference_ids) <= 4 or len(set(reference_ids)) != len(reference_ids):
        raise ValueError("reference register must have one to four uniquely mapped sites")
    if len(effective_ids) != len(reference_ids) or set(effective_ids) != set(reference_ids):
        raise ValueError("effective register cannot be aligned to the reference by ID")
    duration_ns = sum(segment[0] for segment in reference_segments)
    if not 1 <= duration_ns <= 6000 or duration_ns != sum(segment[0] for segment in effective_segments):
        raise ValueError("dynamics inputs must have the same non-empty time domain")
    if any(segment[0] <= 0 for sequence in (reference_segments, effective_segments) for segment in sequence):
        raise ValueError("segment durations must be positive")
    arity = {"site_population": 1, "mean_density": 0, "pair_coexcitation": 2}
    if (
        arity.get(observable_kind) != len(observable_ids)
        or len(set(observable_ids)) != len(observable_ids)
        or not set(observable_ids).issubset(reference_ids)
    ):
        raise ValueError("observable cannot be resolved on the reference register")

    ref_state, ref_probs, ref_value, ref_intervals, ref_norm = _reference(
        reference_sites, reference_segments, reference_c6, observable_kind, observable_ids,
    )
    eff_state, eff_probs, eff_value, eff_intervals, eff_norm = _effective(
        effective_sites, effective_segments, effective_c6, observable_kind, observable_ids,
    )
    permutation = _effective_indices(reference_ids, effective_ids)
    eff_state = eff_state[permutation]
    eff_probs = eff_probs[permutation]
    overlap = np.vdot(ref_state, eff_state)
    phase = overlap / abs(overlap) if overlap else 1.0
    operator_error, hermiticity_error = _operator_errors(ref_intervals, eff_intervals, permutation)
    norm_error = max(ref_norm, eff_norm, float(abs(ref_probs.sum() - 1)), float(abs(eff_probs.sum() - 1)))
    report = {
        "operator_relative_error": operator_error,
        "hermiticity_relative_error": hermiticity_error,
        "state_error": float(np.linalg.norm(eff_state - phase * ref_state)),
        "probability_error": float(np.max(np.abs(eff_probs - ref_probs))),
        "observable_error": abs(eff_value - ref_value),
        "norm_error": norm_error,
        "reference_observable": ref_value,
        "effective_observable": eff_value,
    }
    if not all(math.isfinite(value) for value in report.values()):
        raise FloatingPointError("non-finite dense dynamics residual")
    return {
        **report,
        "reference_probabilities": ref_probs.tolist(),
        "effective_probabilities": eff_probs.tolist(),
    }
