"""Mutation tests exercise the semantic checks independently of file checksums."""
import json
import unittest
import verify


def read(name):
    return [json.loads(s) for s in (verify.DATA / name).read_bytes().splitlines()]


class EvidenceTests(unittest.TestCase):
    def test_native_rejects_altered_observations(self):
        for field, change in (
            ("missing warmup", lambda a: a.pop(0)),
            ("receipt", lambda a: a[-1]["receipts"].__setitem__(1, "00")),
            ("open", lambda a: a[-1]["calls"][2].update(result=1)),
            ("ledger", lambda a: a[-1]["resource_work"][1].__setitem__(2, 17)),
            ("timing", lambda a: a[-1].update(latency_ns=1)),
            ("publication", lambda a: a[-1]["name_records"][1].append({})),
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                rows = read("native-repeat.jsonl")
                change(rows)
                verify.native(rows)

    def test_linux_rejects_altered_observations(self):
        for name in ("linux.jsonl", "firecracker.jsonl"):
            for values in ({"charge_after": 8}, {"duplicate_publications": 1},
                           {"safe_ns": 1}, {"timeout": True}, {"id": "unexpected"}):
                with self.subTest(name=name, values=values), self.assertRaises(ValueError):
                    rows = read(name)
                    next(r for r in rows if r["scenario"] == "lost").update(values)
                    verify.linux(rows, vm=name == "firecracker.jsonl")

    def test_nearest_rank(self):
        self.assertEqual(verify.percentiles([n * 1000000 for n in range(1, 101)]), "50.000 / 95.000")


if __name__ == "__main__":
    unittest.main()
