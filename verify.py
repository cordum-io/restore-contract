"""Recompute the December 2026 study tables from the published observations."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import struct
import sys

DATA = Path(__file__).resolve().parent / "evidence"
APP = "normal precommit lost narrow unknown branch conflict expired consumed".split()


def require(condition, context):
    if not condition:
        raise ValueError(context)


def percentiles(values):
    """Nearest rank in integer nanoseconds, then convert to milliseconds."""
    ordered = sorted(values)
    return " / ".join(f"{ordered[(p * len(ordered) - 1) // 100] / 1e6:.3f}" for p in (50, 95))


def linux(rows, vm=False):
    scenarios = ["lost"] if vm else APP
    phases = {"pilot" if vm else "trace": 1, "warmup": 3, "measured": 100}
    expected = {(f"{p}-{i:03d}" + ("" if vm else "-" + s), p, s)
                for p, n in phases.items() for i in range(n) for s in scenarios}
    seen = set()
    durations = defaultdict(list)
    resolution = []
    for row in rows:
        name, phase, case = row["id"], row["phase"], row["scenario"]
        slot = (name, phase, case)
        require(slot in expected and slot not in seen, f"unexpected or repeated trial {name}")
        seen.add(slot)
        require(row["ok"] is True and row["timeout"] is False and row["first_unexpected"] is None
                and row["duplicate_publications"] == row["budget_discrepancies"] == 0,
                f"{name} observer violation")
        before = 0 if case in ("normal", "precommit", "branch") else 4
        after = 0 if case == "branch" else 4
        require((row["charge_before"], row["charge_after"]) == (before, after), f"{name} charge")
        start, response, end = (row[k] for k in ("restore_ns", "first_response_ns", "safe_ns"))
        if not vm:
            require(row["checkpoint_bytes"] == 2036, f"{name} checkpoint size")
        if case == "normal":
            require(start is response is None and end > 0 and row["normal_elapsed_ns"] > 0, name)
            continue
        require(0 < start <= response, f"{name} first response")
        if case in ("narrow", "expired", "branch"):
            require(end is None, f"{name} unexpected permission")
            continue
        require(response <= end, f"{name} endpoint")
        if vm:
            require(response <= row["owner_permission_ns"] <= row["permission_sent_ns"] <= end,
                    f"{name} VM permission order")
        if case == "unknown":
            gap = row["resolution_to_permission_ns"]
            require(0 < gap <= row["blocked_ns"] <= end - start, f"{name} unresolved window")
            if phase == "measured":
                resolution.append(gap)
        if phase == "measured":
            durations[case].append(end - start)
    require(seen == expected, f"missing trials: {sorted(expected - seen)[:3]}")
    for case in scenarios:
        result = percentiles(durations[case]) if durations[case] else "no timed restore endpoint"
        print(f"  {case:12} 100   {result}")
    if resolution:
        print(f"  resolution   100   {percentiles(resolution)} (subset of unknown)")


def native(rows):
    expected = [(boot, job, job < 2) for boot in range(1, 5) for job in range(34)]
    require([(r["boot"], r["job"], r["warmup"]) for r in rows] == expected, "native slots")
    times = []
    for row in rows:
        pos = f"boot {row['boot']} job {row['job']}"
        job, parent = row["job_id"], row["original"]
        require(job == row["job"] + 1 and parent == 2 * job - 1 and
                row["launched"] == [[parent, 1, 0], [parent + 1, 1, parent]], pos + " lineage")
        publish = row["publication"]
        request = bytes.fromhex(publish["payload"])
        op = int.from_bytes(request[:8], "little")
        require(len(request) == publish["payload_len"] == 80 and op > 0
                and (publish["service"], publish["operation"], publish["result"]) == (3, 8, 0)
                and row["lost"] == [12, 208], pos + " original publish")
        lookup, replay, action = row["calls"]
        for index, (call, service, method, payload) in enumerate((
            (lookup, 4, 2, request[:8]), (replay, 3, 8, request),
            (action, 3, 1, struct.pack("<3Q", 1 << 63, 1, 0)),
        )):
            require(call["request_id"] == 0x1E11 + index and call["flags"] == 0,
                    pos + " request header")
            require((call["service"], call["operation"], call["result"], call["payload"])
                    == (service, method, 0, payload.hex()), pos + " request or status")
        answer = bytes.fromhex(lookup["answer"])
        receipt = bytes.fromhex(replay["answer"])
        require(len(answer) == 224 and answer[:16] == struct.pack("<QQ", op, 3)
                and answer[48:] == receipt and row["receipts"] == [receipt.hex()] * 2
                and receipt[:24] == struct.pack("<3Q", op, job, parent)
                and receipt[64:96] == request[8:40] and len(bytes.fromhex(action["answer"])) == 64
                and row["lookup"] == [0, 3] and row["repeat"] == row["action"] == 0,
                pos + " receipt or open")
        old, new = row["name_records"]
        require(old == new and len(old) == 1 and old[0]["job"] == job
                and old[0]["operation"] == op and old[0]["state"] == 2
                and row["names"] == [[2], [2]] and row["revision"] == [[job + 1]] * 2,
                pos + " publication changed")
        for key in ("file_bytes", "file_objects", "resource_work"):
            initial, final = row[key]
            require(len(initial) == len(final) == 3 and min(initial + final) >= 0, pos + " ledger")
            require((sum(final) - sum(initial) == 4) if key == "resource_work" else initial == final,
                    pos + " " + key)
        stamps = [row[k + "_ns"] for k in ("ended", "start", "lookup", "repeat", "action")]
        elapsed = stamps[-1] - stamps[0]
        require(stamps[0] > 0 and stamps == sorted(set(stamps)) and elapsed == row["latency_ns"],
                pos + " timing")
        require(row["correct"] is True and row["wrong"] == [], pos + " observer verdict")
        if not row["warmup"]:
            times.append(elapsed)
    print(f"  lost         {len(times)}   {percentiles(times)}")


def main():
    checks = {"linux.jsonl": linux, "firecracker.jsonl": lambda rows: linux(rows, vm=True),
              "native-first.jsonl": native, "native-repeat.jsonl": native}
    manifest = (DATA / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    print("Measured rows    n   p50 / p95 (ms, different clocks and workloads)")
    require(len(manifest) == len(checks), "unexpected checksum list")
    for name, check in checks.items():
        data = (DATA / name).read_bytes()
        require(hashlib.sha256(data).hexdigest() + "  " + name in manifest, name + " SHA-256")
        rows = [json.loads(line) for line in data.splitlines()]
        print(f"{name} ({len(rows)} stored rows)")
        check(rows)
    print("All four digests and recorded observation checks passed.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, IndexError, OSError, TypeError) as exc:
        sys.exit(f"Verification failed: {exc}")
