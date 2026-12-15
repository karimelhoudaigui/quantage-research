"""Integration checks for the fixed, trusted Pulser handoff capture worker."""

import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from quantage.rydberg_native_capture import REFERENCE_CASES, capture_trusted_case
from scripts.run_rydberg_native_capture import main


class TrustedCaptureTests(unittest.TestCase):
    def test_per_case_oracle_and_native_boundary(self):
        expected = {
            "positive": ("MATCHED_PROBES", "ACCEPT_WITHIN_SCOPE"),
            "permuted": ("MATCHED_PROBES", "ACCEPT_WITHIN_SCOPE"),
            "wrong_pair": ("MISMATCHED_PROBES", "ACCEPT_WITHIN_SCOPE"),
            "timing_drift": ("UNRESOLVED", "REJECT"),
        }
        self.assertEqual(set(expected), set(REFERENCE_CASES))
        for name, (status, verdict) in expected.items():
            with self.subTest(case=name):
                bundle = capture_trusted_case(name)
                manifest = bundle.manifest
                audit = manifest["callback_audit"]
                self.assertEqual(audit["status"], status, audit.get("reason"))
                self.assertEqual(audit["verifier_verdict"], verdict)
                self.assertEqual(audit["native_acceptance"], "NOT_EVALUATED")
                self.assertEqual(manifest["pasqal_toolkit_controls"], "NOT_EXECUTED")
                self.assertEqual(manifest["qpu_jobs"], 0)
                self.assertEqual(manifest["inference_calls"], 0)
                self.assertEqual(set(bundle.blobs), set(manifest["files_sha256"]))
                for filename, payload in bundle.blobs.items():
                    self.assertEqual(hashlib.sha256(payload).hexdigest(), manifest["files_sha256"][filename])
                self.assertEqual(
                    audit["inputs_sha256"]["sequence"],
                    manifest["files_sha256"]["sequence.raw"],
                )
                if name != "timing_drift":
                    self.assertEqual(audit["probes_checked"], 9)

    def test_named_permutation_and_wrong_pair_challenge(self):
        positive = capture_trusted_case("positive")
        permuted = capture_trusted_case("permuted")
        wrong = capture_trusted_case("wrong_pair")
        self.assertNotEqual(positive.manifest["actual_site_order"], permuted.manifest["actual_site_order"])
        self.assertEqual(set(positive.manifest["actual_site_order"]), set(permuted.manifest["actual_site_order"]))
        self.assertGreater(sum(not x["match"] for x in wrong.manifest["callback_audit"]["probe_results"]), 0)
        for manifest in (positive.manifest, permuted.manifest):
            self.assertTrue(all(x["match"] for x in manifest["callback_audit"]["probe_results"]))

    def test_cli_writes_an_evidence_bundle_without_overwriting(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / "capture"
            self.assertEqual(main(["--case", "positive", "--out", str(out)]), 0)
            manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["callback_audit"]["status"], "MATCHED_PROBES")
            self.assertEqual(set(manifest["files_sha256"]), {x.name for x in out.iterdir()} - {"manifest.json"})
            with self.assertRaises(FileExistsError):
                main(["--case", "positive", "--out", str(out)])

    def test_unknown_cases_fail_without_executing_a_builder(self):
        with self.assertRaisesRegex(ValueError, "unknown trusted"):
            capture_trusted_case("../../untrusted.py")


if __name__ == "__main__":
    unittest.main()
