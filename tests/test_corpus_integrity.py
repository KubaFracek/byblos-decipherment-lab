"""Corpus, split and manifest integrity checks for the Byblos lab.

These tests use only the standard library, so CI does not need to install
the heavier experiment dependencies. Run them with:

    python -m unittest discover -s tests -v
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.ocbi_corpus import load_ocbi  # noqa: E402

SPLITS_PATH = ROOT / "data" / "processed" / "splits.json"
SPLIT_GROUPS = (
    "explored_bronze_tablets",
    "heldout_dunand_canonical_test",
    "heldout_geas_extra_bybl",
    "tentative_non_canonical",
)


class ManifestTest(unittest.TestCase):
    def test_manifest_hashes_match(self) -> None:
        mismatched = []
        for line in (ROOT / "MANIFEST.sha256").read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            digest, rel = line.split(None, 1)
            path = ROOT / rel.strip().lstrip("*")
            self.assertTrue(path.exists(), f"missing manifest entry: {rel}")
            raw = path.read_bytes()
            candidates = {
                hashlib.sha256(raw).hexdigest(),
                hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest(),
                hashlib.sha256(raw.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")).hexdigest(),
            }
            if digest not in candidates:
                mismatched.append(rel)
        self.assertEqual(mismatched, [], "files changed without updating MANIFEST.sha256")


class CorpusTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.inscriptions, cls.groups, cls.hints, cls.marker = load_ocbi()
        cls.splits = json.loads(SPLITS_PATH.read_text(encoding="utf-8"))
        cls.ids = {i.record_id for i in cls.inscriptions}

    def test_corpus_size_is_stable(self) -> None:
        self.assertEqual(len(self.inscriptions), 43)
        self.assertEqual(len(self.ids), 43, "record ids must be unique")

    def test_every_inscription_has_tokens(self) -> None:
        for ins in self.inscriptions:
            n = sum(len(line) for line in ins.lines)
            self.assertGreater(n, 0, ins.record_id)

    def test_tablet_d_is_the_longest_text(self) -> None:
        by_lines = max(self.inscriptions, key=lambda i: len(i.lines))
        self.assertEqual(by_lines.record_id, "d")

    def test_split_ids_exist_in_corpus(self) -> None:
        for group in SPLIT_GROUPS:
            for rid in self.splits[group]:
                self.assertIn(rid, self.ids, f"{group}: {rid}")

    def test_split_groups_do_not_overlap(self) -> None:
        seen: dict[str, str] = {}
        for group in SPLIT_GROUPS:
            for rid in self.splits[group]:
                self.assertNotIn(rid, seen, f"{rid} is in {seen.get(rid)} and {group}")
                seen[rid] = group

    def test_explored_tablets_are_not_in_heldout(self) -> None:
        explored = set(self.splits["explored_bronze_tablets"])
        self.assertEqual(explored, {"c", "d"})
        heldout = set(self.splits["heldout_dunand_canonical_test"]) | set(
            self.splits["heldout_geas_extra_bybl"]
        )
        self.assertEqual(explored & heldout, set())


if __name__ == "__main__":
    unittest.main()
