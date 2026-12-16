"""Data integrity checks for the unified authored corpus, not runtime quality."""
import hashlib
import json
from pathlib import Path
import unicodedata
import unittest
from collections import Counter

ROOT = Path(__file__).resolve().parent
BANK = ROOT / "authored" / "unified"

def read_rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]

def normal(text):
    return " ".join(unicodedata.normalize("NFC", text).split())

def blob_sha(path):
    content = path.read_bytes()
    return hashlib.sha1(b"blob " + str(len(content)).encode("ascii") + b"\0" + content).hexdigest()

class UnifiedDialogueInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stats = json.loads((BANK / "inventory.json").read_text(encoding="utf-8"))
        cls.master = read_rows(BANK / "master-utterances.jsonl")
        cls.declarations = [row for path in cls.stats["catalog_parts"] for row in read_rows(ROOT / path)]

    def test_master_preserves_every_origin(self):
        expected = Counter()
        for declaration in self.declarations:
            text = normal(declaration["text"])
            origin = {k: v for k, v in declaration.items() if k != "text"}
            expected[(text, json.dumps(origin, sort_keys=True))] += 1
        actual = Counter()
        for row in self.master:
            self.assertTrue(row["origins"])
            for origin in row["origins"]:
                actual[(normal(row["text"]), json.dumps(origin, sort_keys=True))] += 1
        self.assertEqual(actual, expected)
        self.assertEqual(len(self.master), len({normal(row["text"]) for row in self.master}))
        self.assertEqual(len(self.master), len({row["id"] for row in self.master}))
        self.assertEqual(len(self.master), self.stats["unique_normalized_utterances"])
        self.assertEqual(len(self.declarations), self.stats["raw_declarations"])
        self.assertEqual(len(self.declarations) - len(self.master), self.stats["duplicate_declarations"])

    def test_source_blobs_remain_intact(self):
        seen = set()
        for row in self.declarations:
            key = (row["source"], row["blob"])
            if key in seen:
                continue
            seen.add(key)
            path = ROOT / row["source"]
            if key == ("authored/private_life.json", "3702a744e1f484fd90e1498d88469c59f7b109ed"):
                path = BANK / "source-snapshots/private_life-3702a744.json"
            if key == ("authored/opinions500/rejoinders.tsv", "1b29702a215965b28e0e63b7968bc08a5e5cdb43"):
                path = BANK / "source-snapshots/opinion-rejoinders-1b29702a.tsv"
            if key == ("authored/opinions500/02-conflict-creation.txt", "963b060ae4476751f2b6bce5bc7572579baa589b"):
                path = ROOT / "authored/unified/source-snapshots/02-conflict-creation-963b060a.txt"
            if key == ("authored/opinions500/03-spectacle-company.txt", "84b141ef534af7b5c19b387c967f1cbf82baf9fb"):
                path = ROOT / "authored/unified/source-snapshots/03-spectacle-company-84b141ef.txt"
            if key == ("authored/opinions500/04-arts-daily.txt", "ff2c68a6bb26581682afbe97682974861821fb36"):
                path = ROOT / "authored/unified/source-snapshots/04-arts-daily-ff2c68a6.txt"
            if key == ("authored/opinions500/05-inward-legacy.txt", "35d4d933a80ed54ead16320091d24dd42053bd3a"):
                path = ROOT / "authored/unified/source-snapshots/05-inward-legacy-35d4d933.txt"
            self.assertTrue(path.is_file(), row["source"])
            # Git may convert LF to CRLF on Windows checkouts.
            content = path.read_bytes()
            raw = content.replace(b"\r\n", b"\n")
            lf_sha = hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
            self.assertIn(row["blob"], (blob_sha(path), lf_sha), row["source"])

    def test_hourly_packet_schema_and_ids(self):
        packets = [q for p in sorted((BANK / "hourly").glob("*.jsonl")) for q in read_rows(p)]
        self.assertEqual(len(packets), self.stats["hourly_packets"])
        self.assertEqual(len(packets), len({q["id"] for q in packets}))
        for q in packets:
            self.assertEqual(len(q["triggers"]), 3, q["id"])
            self.assertEqual(len(q["replies"]), 2, q["id"])
            self.assertTrue(q["followup"]["visitor"], q["id"])
            self.assertTrue(q["followup"]["reply"], q["id"])
            self.assertTrue(q["exclude"], q["id"])
            self.assertTrue(q["provenance"], q["id"])
        self.assertEqual(sum(len(q["triggers"]) for q in packets), self.stats["hourly_triggers"])
        self.assertEqual(sum(len(q["replies"]) + 1 for q in packets), self.stats["hourly_replies_and_rejoinders"])

    def test_private_gates_preserved(self):
        cards = json.loads((ROOT / "authored/private_life.json").read_text(encoding="utf-8"))
        origins = [q for q in self.declarations if q["kind"] == "private_life"]
        for origin in origins:
            card_index = int(origin["locator"].split("/")[1])
            card = cards[card_index]
            self.assertEqual(origin["gate"], card["gate"])
            self.assertEqual(origin["events"], card["events"])
            self.assertIn(origin["section"], ("opening", "detail", "private"))

if __name__ == "__main__":
    unittest.main()
