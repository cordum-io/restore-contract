"""Check the recorded example and a few ways a published result could be wrong."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import unittest

from evidence.busybox.check import review


def record():
    path = Path(__file__).resolve().parent / "evidence" / "busybox" / "record.json"
    return json.loads(path.read_text(encoding="utf-8"))


class BusyBoxTests(unittest.TestCase):
    def test_record(self):
        with redirect_stdout(StringIO()):
            review(record())

    def test_rejects_inconsistent_observations(self):
        for case in ("calls", "counters", "silent exit", "manifest", "control"):
            data = record()
            obs = data["guest_observations"]
            echo = obs["programs"]["l1"]
            if case == "calls":
                echo["entry_numbers"].reverse()
            elif case == "counters":
                echo["unsupported_counts"]["228"] = 1
            elif case == "silent exit":
                obs["programs"]["l2"]["exit_status"] = 0
            elif case == "manifest":
                raw = bytearray.fromhex(obs["published_receipt_hex"])
                raw[104] ^= 1
                obs["published_receipt_hex"] = raw.hex()
            else:
                data["linux_reference"]["l2"]["combined"]["stderr"] = "error"
            with self.subTest(case=case), self.assertRaises(ValueError), redirect_stdout(StringIO()):
                review(data)


if __name__ == "__main__":
    unittest.main()
