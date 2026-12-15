"""Offline regression tests for the read-only Codex research-gate launcher.

The Codex executable is always replaced with a local stub. No API is called.
"""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "run_read_only_gate.sh"
SUPERVISOR = ROOT / "scripts" / "limit_agent_runtime.py"


class ResearchGateLauncherTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        base = Path(self.temp.name)
        self.repo = base / "repo"
        self.repo.mkdir()
        bin_dir = base / "bin"
        bin_dir.mkdir()
        fixture_files = {
            "AGENTS.md": "# Research instructions",
            "research/state.md": "# Research state",
            "campaigns/00-read-only-gate.md": "Read-only review.",
            "config/policy.json": json.dumps({"external_spend_eur": 0, "qpu_submission_enabled": False, "seconds_per_cycle": 60}),
            ".research-harness/output/.gitignore": "*\n!.gitignore\n",
            ".codex/config.toml": "[agents]\nenabled = true\n",
            ".codex/agents/prior-art.toml": 'name = "prior_art"',
            ".codex/agents/physics.toml": 'name = "physics"',
            ".codex/agents/formal.toml": 'name = "formal"',
            ".codex/agents/evaluation.toml": 'name = "evaluation"',
        }
        for path, data in fixture_files.items():
            dest = self.repo / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(data, encoding="utf-8")
        launcher = self.repo / "scripts/run_read_only_gate.sh"
        launcher.parent.mkdir(exist_ok=True)
        shutil.copyfile(SCRIPT, launcher)
        shutil.copyfile(SUPERVISOR, launcher.parent / "limit_agent_runtime.py")

        fake = bin_dir / "codex"
        fake.write_text("""#!/usr/bin/env python3
import os
from pathlib import Path
import sys
args = sys.argv[1:]
if args == ['--version']:
    print('codex test-only')
    sys.exit(0)
Path(os.environ['FAKE_CODEX_CALLED']).write_text('yes')
assert args[0] == 'exec' and '--json' in args and '--sandbox' in args
assert '--strict-config' in args
assert args[args.index('--sandbox') + 1] == 'read-only'
assert '--model' in args and args[args.index('--model') + 1] == 'gpt-6.2-sol'
assert args[-1] == '-'
assert sys.stdin.read().startswith('Read-only')
mode = os.environ.get('FAKE_CODEX_MODE', 'success')
if mode == 'error':
    sys.exit(17)
if mode == 'timeout':
    import time
    time.sleep(3)
if mode == 'success':
    Path(args[args.index('--output-last-message') + 1]).write_text('Mock research gate report')
print('{"type":"turn.completed"}')
""", encoding="utf-8")
        fake.chmod(0o755)
        self.called = base / "called"
        self.env = {
            **os.environ,
            "PATH": f"{bin_dir}:{os.environ['PATH']}",
            "FAKE_CODEX_CALLED": str(self.called),
            "QUANTAGE_MODEL": "gpt-6.2-sol",
            "QUANTAGE_CONFIRM_TRUSTED_ENVIRONMENT": "yes",
        }
        self.git("init", "-q")
        self.git("config", "user.name", "CI Test")
        self.git("config", "user.email", "test@example.org")
        self.git("config", "commit.gpgsign", "false")
        self.git("add", ".")
        self.git("commit", "-qm", "test fixture")

    def git(self, *args):
        return subprocess.run(
            ["git", *args], cwd=self.repo, capture_output=True, text=True, check=True
        ).stdout

    def authorize(self):
        (self.repo / "config/policy.json").write_text(
            json.dumps({"external_spend_eur": 0.01, "qpu_submission_enabled": False, "seconds_per_cycle": 60,
                        "research_gate_authorization": {"approval_ref": "test-only",
                            "agents_sha256": hashlib.sha256((self.repo / "AGENTS.md").read_bytes()).hexdigest(),
                            "trusted_environment_reviewed": True, "external_budget_reviewed": True}}), encoding="utf-8"
        )
        self.git("add", "config/policy.json")
        self.git("commit", "-qm", "test fixture budget")

    def launch(self, **overrides):
        return subprocess.run(
            ["bash", "scripts/run_read_only_gate.sh"],
            cwd=self.repo,
            env={**self.env, **overrides},
            capture_output=True,
            text=True,
            timeout=15,
        )

    def outputs(self):
        return list((self.repo / ".research-harness/output").glob("*/"))

    def test_zero_budget_blocks_before_model_execution(self):
        result = self.launch(QUANTAGE_CONFIRM_PAID_RUN="yes")
        self.assertEqual(result.returncode, 2)
        self.assertIn("does not authorize", result.stderr)
        self.assertFalse(self.called.exists())
        self.assertFalse(self.outputs())

    def test_qpu_enabled_policy_blocks(self):
        self.authorize()
        policy_path = self.repo / "config/policy.json"
        policy = json.loads(policy_path.read_text())
        policy["qpu_submission_enabled"] = True
        policy_path.write_text(json.dumps(policy))
        self.git("add", "config/policy.json")
        self.git("commit", "-qm", "test fixture with QPU enabled")
        result = self.launch(QUANTAGE_CONFIRM_PAID_RUN="yes")
        self.assertEqual(result.returncode, 2)
        self.assertFalse(self.called.exists())

    def test_timeout_limit_must_not_exceed_policy(self):
        self.authorize()
        result = self.launch(QUANTAGE_CONFIRM_PAID_RUN="yes", QUANTAGE_MAX_WALL_SECONDS="bad")
        self.assertEqual(result.returncode, 2)
        self.assertFalse(self.called.exists())

    def test_bounded_timeout_terminates_model(self):
        self.authorize()
        result = self.launch(
            QUANTAGE_CONFIRM_PAID_RUN="yes",
            QUANTAGE_MAX_WALL_SECONDS="1",
            FAKE_CODEX_MODE="timeout",
        )
        self.assertEqual(result.returncode, 124, result.stderr)
        (output,) = self.outputs()
        self.assertEqual((output / "run-status.txt").read_text().strip(), "timeout")
        self.assertEqual((output / "exit-code.txt").read_text().strip(), "124")

    def test_missing_model_identifier_blocks(self):
        self.authorize()
        result = self.launch(QUANTAGE_CONFIRM_PAID_RUN="yes", QUANTAGE_MODEL="")
        self.assertEqual(result.returncode, 2)
        self.assertIn("set QUANTAGE_MODEL explicitly", result.stderr)
        self.assertFalse(self.called.exists())

    def test_missing_acknowledgment_blocks(self):
        self.authorize()
        result = self.launch(QUANTAGE_CONFIRM_PAID_RUN="no")
        self.assertEqual(result.returncode, 2)
        self.assertIn("QUANTAGE_CONFIRM_PAID_RUN", result.stderr)
        self.assertFalse(self.called.exists())

    def test_numeric_budget_alone_does_not_authorize_run(self):
        self.authorize()
        path = self.repo / "config/policy.json"
        policy = json.loads(path.read_text())
        del policy["research_gate_authorization"]
        path.write_text(json.dumps(policy))
        self.git("add", "config/policy.json")
        self.git("commit", "-qm", "remove test authorization")
        result = self.launch(QUANTAGE_CONFIRM_PAID_RUN="yes")
        self.assertEqual(result.returncode, 2)
        self.assertFalse(self.called.exists())

    def test_changed_reviewed_instructions_block_run(self):
        self.authorize()
        (self.repo / "AGENTS.md").write_text("Changed reviewed instructions")
        self.git("add", "AGENTS.md")
        self.git("commit", "-qm", "change reviewed instructions")
        result = self.launch(QUANTAGE_CONFIRM_PAID_RUN="yes")
        self.assertEqual(result.returncode, 2)
        self.assertFalse(self.called.exists())

    def test_missing_trusted_environment_acknowledgment_blocks(self):
        self.authorize()
        result = self.launch(QUANTAGE_CONFIRM_PAID_RUN="yes", QUANTAGE_CONFIRM_TRUSTED_ENVIRONMENT="")
        self.assertEqual(result.returncode, 2)
        self.assertIn("QUANTAGE_CONFIRM_TRUSTED_ENVIRONMENT", result.stderr)
        self.assertFalse(self.called.exists())

    def test_dirty_checkout_blocks(self):
        self.authorize()
        (self.repo / "AGENTS.md").write_text("Modified")
        result = self.launch(QUANTAGE_CONFIRM_PAID_RUN="yes")
        self.assertEqual(result.returncode, 2)
        self.assertFalse(self.called.exists())

    def test_missing_specialist_configuration_blocks_before_model_execution(self):
        self.authorize()
        (self.repo / ".codex/agents/physics.toml").unlink()
        self.git("add", "-A")
        self.git("commit", "-qm", "test fixture with missing role")
        result = self.launch(QUANTAGE_CONFIRM_PAID_RUN="yes")
        self.assertEqual(result.returncode, 2)
        self.assertIn("missing Codex agent configuration", result.stderr)
        self.assertFalse(self.called.exists())

    def test_success_records_report_and_remains_git_clean(self):
        self.authorize()
        result = self.launch(QUANTAGE_CONFIRM_PAID_RUN="yes")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.called.exists())
        (output,) = self.outputs()
        self.assertEqual((output / "exit-code.txt").read_text().strip(), "0")
        self.assertEqual((output / "run-status.txt").read_text().strip(), "complete")
        self.assertIn("Mock research", (output / "report.md").read_text())
        self.assertIn("read-only", (output / "metadata.txt").read_text())
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_model_error_is_not_recorded_as_success(self):
        self.authorize()
        result = self.launch(QUANTAGE_CONFIRM_PAID_RUN="yes", FAKE_CODEX_MODE="error")
        self.assertEqual(result.returncode, 17)
        (output,) = self.outputs()
        self.assertEqual((output / "exit-code.txt").read_text().strip(), "17")
        self.assertEqual((output / "run-status.txt").read_text().strip(), "codex_error")

    def test_missing_report_is_not_recorded_as_success(self):
        self.authorize()
        result = self.launch(QUANTAGE_CONFIRM_PAID_RUN="yes", FAKE_CODEX_MODE="empty")
        self.assertEqual(result.returncode, 2)
        (output,) = self.outputs()
        self.assertEqual((output / "exit-code.txt").read_text().strip(), "0")
        self.assertEqual((output / "run-status.txt").read_text().strip(), "missing_final_report")


if __name__ == "__main__":
    unittest.main()
