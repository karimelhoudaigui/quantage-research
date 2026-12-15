# Trusted Pulser 1.9 capture, not native toolkit admission

This experiment follows the [data-only handoff witness](14_NATIVE_HANDOFF_WITNESS.md) and is stacked on fork PR #6. It is an executable **local SDK control**, not a prospective agent evaluation. No generated Python, hardware, cloud credentials, model inference or confidential reference answers are accessed.

## What the worker executes

`quantage/rydberg_native_capture.py` constructs a reviewed three-site `AnalogDevice` sequence using Pulser 1.9.0 directly, serializes the actual `Sequence.to_abstract_repr()` output, and invokes a one-argument `compute_observable(counts)` callback defined in the same reviewed module. The callback receives all `2^N` basis outcomes and an asymmetric mixed-count challenge. It records the actual `sequence.register.qubit_ids` order, control source, callback-source file bytes, their SHA-256 digests, exact probe counts, and numerical callback outputs.

The capture is compared by the existing `audit_callback_trace` checker against immutable **public development** contracts. The builder is independent of `quantage.rydberg_sdk.compile_sequence`; the verifier still uses the shared Pulser SDK. The reported byte hashes bind evidence files, **not** the execution environment or the runtime callback closure. The selected pair and site order are recorded in the manifest; this does not provide cryptographic attestation.

Four deliberately narrow controls are exercised: a correct asymmetric pair; the same named pair with permuted register order; a wrong observable pair; and a valid Pulser sequence with a deliberate change in pulse duration. Expected local verdicts are `MATCHED_PROBES`, `MATCHED_PROBES`, `MISMATCHED_PROBES`, and `UNRESOLVED` respectively. The timing-drift case should be rejected by the supplied-contract verifier before callback scoring. These are development controls—not new, blinded research outcomes.

## Reproduction

Use the existing pinned dependencies in `requirements-rydberg-local.txt` (Pulser 1.9.0, NumPy 2.4.4, SciPy 1.17.1, QuTiP 5.2.3) and Python 3.11:

```bash
python -m pip install -r requirements-rydberg-local.txt
python -m unittest discover -s tests -p test_rydberg_native_capture.py -v
python -m scripts.run_rydberg_native_capture --case positive --out /tmp/rydberg-positive-capture
```

The CLI refuses an existing output directory and writes a manifest **after** the evidence files. It does not import candidate modules; it writes only to the explicitly selected `--out` directory. Run it outside the repository if you wish to keep the working tree clean. The output includes the actual sequence export, source/declaration/observable references, a trusted callback implementation file, a callback probe trace, and an auditable manifest. The attached tests also verify the repository remains simulation-only.

## What remains unestablished

1. This worker does **not** execute Pasqal's pinned `pasqal-io/agent-marketplace` runner. The toolkit's native GO/NO-GO and its applicability rules are **NOT_EXECUTED**. It does not show improvement over Pasqal-native checks.
2. A user-supplied module or agent-created callback must **not** be substituted in this worker. That would cross an unqualified Python execution boundary. A separately reviewed worker sandbox and explicit native interface evaluation are prerequisites.
3. Bitstring convention is declared and probed on synthetic counts; this control does not yet verify the count ordering produced by an actual simulator backend.
4. A passing small set of probes is not a proof of arbitrary callback correctness. The reference contract is supplied, so correctness of natural-language interpretation is not established.
5. The next small PR should extract the native toolkit's acceptance rule and capture the `atom_order` of its actual results on a pinned, supported specimen. It must distinguish a toolkit adaptation from the unmodified workflow.
