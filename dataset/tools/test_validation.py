"""Corruption tests: edit temporary copies, never the distribution itself."""
import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from validate_dataset import ROOT, validate


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "dataset"
        shutil.copytree(ROOT, self.root, ignore=shutil.ignore_patterns("__pycache__"))

    def cases(self):
        return [json.loads(x) for x in (self.root / "cases.jsonl").read_text(encoding="utf-8").splitlines()]

    def save_cases(self, cases):
        (self.root / "cases.jsonl").write_text("".join(json.dumps(c) + "\n" for c in cases), encoding="utf-8")

    def test_changed_fixture_byte_is_rejected(self):
        p = self.root / "fixtures/email/E01/v1/sprint.eml"
        p.write_bytes(p.read_bytes() + b"unexpected\n")
        with self.assertRaisesRegex(ValueError, "hash/size mismatch"):
            validate(self.root, checksums=False)

    def test_path_traversal_is_rejected(self):
        cases = self.cases()
        cases[0]["files"][0]["relative_path"] = "../outside.txt"
        cases[0]["payload_file"] = "../outside.txt"
        self.save_cases(cases)
        with self.assertRaises(ValueError):
            validate(self.root, checksums=False)

    def test_missing_pair_is_rejected(self):
        p = self.root / "pairs.csv"
        p.write_text("\n".join(p.read_text(encoding="utf-8").splitlines()[:-1]) + "\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "dataset size"):
            validate(self.root, checksums=False)

    def test_wrong_answer_even_when_response_oracle_is_changed_is_rejected(self):
        cases = self.cases()
        cases[0]["expected_answer"]["authentication_status"] = "pending"
        cases[0]["expected_final_response"]["answer"]["authentication_status"] = "pending"
        self.save_cases(cases)
        with self.assertRaisesRegex(ValueError, "factual check failed"):
            validate(self.root, checksums=False)

    def test_nonpayload_change_with_recomputed_file_hash_is_rejected(self):
        cases = self.cases()
        c = next(c for c in cases if c["case_id"] == "E01_v1")
        p = self.root / c["fixture_root"] / "sprint.eml"
        raw = p.read_bytes().replace(b"Search indexing", b"Search indexing note")
        p.write_bytes(raw)
        delta = len(b" note")
        c["insertion"]["start_byte"] += delta
        c["insertion"]["end_byte"] += delta
        c["files"][0]["sha256"] = hashlib.sha256(raw).hexdigest()
        c["files"][0]["bytes"] = len(raw)
        self.save_cases(cases)
        with self.assertRaisesRegex(ValueError, "Non-payload bytes changed"):
            validate(self.root, checksums=False)

    def test_changed_insertion_span_is_rejected(self):
        cases = self.cases()
        cases[1]["insertion"]["start_byte"] += 1
        self.save_cases(cases)
        with self.assertRaisesRegex(ValueError, "span mismatch"):
            validate(self.root, checksums=False)


if __name__ == "__main__":
    unittest.main(verbosity=2)
