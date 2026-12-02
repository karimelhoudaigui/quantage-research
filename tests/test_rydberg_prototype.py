"""Focused boundary regressions for the data-only Rydberg prototype."""

from fractions import Fraction
import json
import os
from pathlib import Path
import tempfile
import unittest

from quantage.rydberg_contract import InvalidData, Observable, decode_json, estimate_from_counts
from quantage.rydberg_verify import _read_file, verify


EVIDENCE = (
    Path(__file__).resolve().parents[1] / "runs" / "20261130-p2-ryd-02-prototype"
    / "development" / "cases" / "rabi"
)


class DataBoundaries(unittest.TestCase):
    def test_extreme_decimal_exponents_are_rejected_as_input_errors(self):
        for sign in ("", "-"):
            with self.subTest(sign=sign), self.assertRaises(InvalidData):
                decode_json(f'{{"duration":1e{sign}999999999999999999999}}'.encode())

    def test_duplicate_keys_cannot_override_the_first_value(self):
        with self.assertRaises(InvalidData):
            decode_json(b'{"unit":"MHz","unit":"rad/us"}')

    def test_fifo_is_rejected_without_waiting_for_a_writer(self):
        with tempfile.TemporaryDirectory() as directory:
            fifo = Path(directory) / "fifo"
            os.mkfifo(fifo)
            with self.assertRaisesRegex(ValueError, "regular file"):
                _read_file(fifo)

    def test_exact_count_estimator_respects_site_names_and_bits(self):
        observable = Observable("pair_coexcitation", ("zeta", "mid"))
        sites, counts = ("zeta", "alpha", "mid"), {"101": 3, "110": 1}
        self.assertEqual(estimate_from_counts(observable, sites, counts), Fraction(3, 4))
        self.assertEqual(
            estimate_from_counts(observable, ("alpha", "mid", "zeta"), {"011": 3, "101": 1}),
            Fraction(3, 4),
        )
        self.assertEqual(estimate_from_counts(Observable("mean_density", ()), sites, counts), Fraction(2, 3))
        with self.assertRaises(InvalidData):
            estimate_from_counts(observable, sites, {"101": 0})


class DevelopmentReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = tuple(
            (EVIDENCE / name).read_bytes()
            for name in ("source.json", "contract.json", "declaration.json", "sequence.raw", "observable.json")
        )

    def test_invalid_decimals_yield_an_explicit_candidate_diagnostic(self):
        data = list(self.inputs)
        data[2] = data[2].replace(b'"value": 320', b'"value": 1e999999999999999999999', 1)
        report = verify(*data)
        self.assertEqual(report["verdict"], "REJECT")
        check = next(item for item in report["checks"] if item["check_id"] == "declaration.structure")
        self.assertEqual(check["status"], "FAIL")

    def test_duration_arbitrarily_close_to_integer_keeps_its_obligation(self):
        data = list(self.inputs)
        data[2] = data[2].replace(b'"value": 320', b'"value": 320.0000000000000001', 1)
        report = verify(*data)
        self.assertEqual(report["verdict"], "REJECT")
        check = next(item for item in report["checks"] if item["check_id"] == "declaration.structure")
        self.assertIn("integral ns", check["evidence"]["reason"])

    def test_oversized_coordinates_have_a_serializable_diagnostic(self):
        data = list(self.inputs)
        contract = json.loads(data[1])
        contract["specification"]["sites"][0].update(x=1.7976931348623157e308, y=1.7976931348623157e308)
        data[1] = json.dumps(contract).encode()
        report = verify(*data)
        self.assertEqual(report["verdict"], "REJECT")
        self.assertIn("radius", next(item for item in report["checks"] if item["check_id"] == "device.local")["evidence"]["path"])
        json.dumps(report, allow_nan=False)


if __name__ == "__main__":
    unittest.main()
