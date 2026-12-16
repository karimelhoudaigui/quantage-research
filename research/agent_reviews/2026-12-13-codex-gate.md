# QuantAge: first API-backed, read-only scientific gate

**Status:** agent-generated review record; independent scientific adjudication pending. Not an empirical finding, formal proof, or authorization for the prospective experiment.

## Provenance

- Date: 2026-12-13 UTC.
- Fork: `fraware/quantage-research`.
- Research run: [GitHub Actions #49096077693](https://github.com/fraware/quantage-research/actions/runs/49096077693), completed successfully.
- Workflow commit: `6f44eaf7c77c522029a444f77bbbbae619f42c45`; branch `experiments/20261213-codex-gate`.
- Model: `gpt-6.2-sol`, low reasoning effort, Codex CLI 0.172.0 configured through pinned `openai/codex-action`.
- Full report: [byte-identical archived model output](2026-12-13-codex-gate-original.md), originally run artifact `quantage-scientific-gate-report` (seven-day retention; artifact ID 16668259366).
- Original ZIP SHA-256: `f2cd93239b1853b985cd400f464e8908fce06808d192d57195af07e64548bc57`; original Markdown Git blob SHA-1: `55ad41edc38ed3eed8558a74ce6257f51ce13854`. The downloaded ZIP and extracted Markdown were checked against their recorded SHA-256 digests before archival. A manual review and pattern-based credential check found no apparent credential material; this is not a guarantee against all sensitive content.
- Full report SHA-256: `2afc17c77ad50364668e4aca84bae213a747c4b348785a6473f72a615fdc8c60`.
- Permissions: read-only project review; GitHub token `contents: read`; no QPU submission; the experiment checkout contains a one-run administrative exception in `AGENTS.md` and `external_spend_eur: 3` in `config/policy.json`, scoped to the isolated workflow. The workflow used a ten-minute job timeout; actual billing was not independently verified, and the planned budget was not a technical billing ceiling. The normal `main` policy was not modified. This archival PR grants no further spending authorization. The archived report is unedited model output, not an endorsement or independently verified scientific review.

The primary reviewer reported that `prior_art`, `physics`, and `formal` ran as separate specialist threads. An attempted `evaluation` specialist was blocked by the session thread limit, so evaluation was integrated by the coordinating agent. Treat the four-workstream content as **three specialist threads plus an integrator fallback**; it is not an independent external review. No fresh outside literature search or prospective candidate study occurred.

## Recorded review decision

**Prioritize a native artifact-and-observable handoff witness.** The first implementation PR should establish whether a real, pinned Pasqal toolkit candidate can be observed consistently by native checks and the QuantAge supplied-contract verifier.

Required observations for the first witness:

1. Record the pinned toolkit and Pulser versions, a trusted, asymmetric three-site request, its native acceptance evidence, and the same effective Pulser artifact consumed by QuantAge.
2. Preserve immutable sequence bytes, Device identity and digest, requested versus effective pulse timing, ordered site IDs, bit mapping and observable identity.
3. Include a positive case, an order permutation that should preserve meaning, and a negative wrong-pair or timing-drift case. Explain when the available native path needs adaptation, including its effect on coverage and cost.
4. Keep any imported candidate Python and callback code outside the experiment until isolated execution with network, secrets, filesystem and resource restrictions is demonstrated.
5. Produce repeatable local tests with explicit `PASS`, `FAIL`, `UNKNOWN`, and `NOT_APPLICABLE` classifications, or report a blocked integration if equivalence cannot be established.

This handoff is a **feasibility and identification** milestone. It does not show that an agent is more reliable.

## Scientific status preserved

- C19's preregistered improvement threshold was not reached: guided 13/20, self-revision 12/20, direct generation 15/20. The observed one-case gain is not a successful H19 result.
- P2-RYD-02 reported 18/18 expected classifications on deterministic development fixtures (6 accept, 8 reject, 4 abstain), with zero LLM candidate evaluations. That is not an estimated agent error rate.
- The existing Lean theorem bounds a numerator under explicit natural-number assumptions. It does not establish Python/Pulser correctness.
- The C23 public gold files must not be used as a private future holdout.

## Next candidate PRs, proposed rather than executed

1. Native handoff witness and reproducible acceptance rule.
2. Deterministic constructor baseline on the same supported contracts.
3. Lean estimator/order obligations plus exhaustive small-case conformance checks.
4. Family-disjoint evaluation manifest and blinded annotation design.
5. Separately authorized feasibility pilot, then a prospective study if the pilot supports it.

**Hold point:** independently check the source references and native toolkit behavior before implementing or freezing the prospective protocol. Do not equate specialist-model agreement with independent scientific review.
