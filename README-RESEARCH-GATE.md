# Read-only research-gate campaign

This campaign implements the first read-only part of [upstream issue #2](https://github.com/karimelhoudaigui/quantage-research/issues/2). It requires the four project-scoped Codex specialist definitions under `.codex/agents/` to be installed in the checkout. Merge the review-agent contribution before this launcher. It does not run new LLM benchmarks, modify research results, or exercise quantum hardware.

Run from a clean, trusted Codex checkout after installing Codex CLI and configuring your own account credentials. Before authorizing a paid run, verify that Codex recognizes the intended project-scoped agents. The launcher passes `--strict-config` to reject unrecognized configuration keys, but this does not establish that the agents were spawned successfully. The launcher checks for their files but cannot prove they were loaded by a particular Codex installation. The repository currently has `external_spend_eur: 0`. Before any API-billed run, obtain explicit authorization and update that value in a separate reviewed policy change. Configure billing limits externally; this launcher cannot enforce a hard upper bound on provider charges.

After separate maintainer authorization, the reviewed policy must contain a `research_gate_authorization` object with a nonempty `approval_ref`, `agents_sha256` equal to the SHA-256 of the reviewed `AGENTS.md` bytes, and both `trusted_environment_reviewed` and `external_budget_reviewed` set to true. These are administrative records, not authentication or technical enforcement. No such authorization is introduced by this PR. A positive numeric budget alone is rejected. The operator must verify an isolated account/profile, absence of write-capable integrations, no protected data, and provider-side budget controls before acknowledging the environment.

After authorization:

```bash
QUANTAGE_MODEL=gpt-6.2-sol QUANTAGE_CONFIRM_PAID_RUN=yes QUANTAGE_CONFIRM_TRUSTED_ENVIRONMENT=yes bash scripts/run_read_only_gate.sh
```

The launcher also requires `qpu_submission_enabled: false`, a positive policy `seconds_per_cycle` no greater than 7,200 seconds, and a clean Git worktree. A process-group supervisor enforces this wall-time bound. To shorten it further, set `QUANTAGE_MAX_WALL_SECONDS=300` (the override never increases the policy limit). A timeout produces exit code 124, `run-status.txt=timeout`, and any partial execution logs. This is a best-effort POSIX process-group bound, **not an API spending cap**. Use project-level provider spending limits in addition to this mechanism.

The repository's `AGENTS.md` also forbids external spending. Before any paid run, explicitly reconcile that instruction and `config/policy.json` in a separately reviewed authorization change; do not treat a positive numeric policy value as sufficient scientific or financial authorization.

`QUANTAGE_MODEL` is required. Set it to the exact model identifier available in your Codex account and approved in your research protocol. The value is recorded with the starting commit and Codex version; a model name alone does not pin provider-side weights or deployment revisions.

The run creates `.research-harness/output/<timestamp>-<sha>-<pid>/` with a metadata file, full event stream, stderr, the Codex exit code, a separate run-status file and the final report. All output is Git-ignored and created with restrictive local permissions. Review it for secrets and sensitive material before sharing it. Read-only sandboxing prevents filesystem edits by the agent but is **not** a confidentiality boundary; sensitive or prospective held-out answers should not be present in its workspace. **Important:** Codex's read-only filesystem sandbox does not itself prevent write operations through configured MCP servers, apps or plugins. Use a reviewed Codex profile with no write-capable external integrations and keep protected evaluation answers and unrelated credentials outside the agent workspace. Separate agent contexts do not constitute an independent human scientific referee.

The launcher records the policy digest and operator acknowledgment. It does not verify the approval reference, provider-side billing controls, or tool isolation; these remain external review obligations. It must not be used as an autonomous security boundary.

The outcome of this gate is a ranked, evidence-grounded first implementation PR, not a claim that an agent workflow or quantum experiment succeeded.
