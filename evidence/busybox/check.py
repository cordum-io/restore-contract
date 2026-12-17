"""Read the public projection. With --linux PATH also repeat both Linux controls."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import tempfile

BINARY_SHA = "7ae95c260622412ceba6eb9f45d68f616cdc091a1d71d6c0a08b5875bb2c31dd"
MANIFEST = "e0f450bbf342d1e38c1105bc92b68798b638afafbc2b8db3aea680b14213cbc3"
REFUSED = ("set_tid_address", "set_robust_list", "rseq", "prlimit64", "readlinkat",
           "getrandom", "clock_gettime", "newfstatat", "prctl", "getuid", "getgid",
           "setgid", "setuid")
CASES = {"l1": (["busybox", "echo", "berlingot"], "berlingot\n", 0),
         "l2": (["busybox", "false"], "", 1)}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def review(data):
    guest = data["guest_observations"]
    check(data["binary"]["member"]["sha256"] == BINARY_SHA, "binary pin")
    check(guest["outcome"] == "pass" and guest["first_mismatch"] is None, "guest result")
    expected = (["fixture_sha256", "user-entry"] + ["process-created"] * 7 +
                ["linux-first-native-exiting", "linux-first-sealed", "linux-first-published",
                 "linux-first-done", "user-work-done", "linux-first-judged", "exit_65"])
    check(guest["ordered_events"] == expected, "event order")
    programs = guest["programs"]
    check(programs["n"]["exit_status"] == 7, "native exit")
    check(data["handled_numbers"] == [1, 10, 12, 60, 158, 231], "handled set")
    streams = {"n.stdout": data["expected_native_output"].encode()}
    for key, (argv, output, status) in CASES.items():
        g = programs[key]
        check((g["argv"], g["exit_status"]) == (argv, status), key + " terminal")
        control = data["linux_reference"][key]
        for variant in ("baseline", "combined"):
            row = control[variant]
            check((row["stdout"], row["stderr"], row["exit_status"]) == (output, "", status),
                  key + " Linux " + variant)
        calls = [data["syscall_names"][str(i)] for i in g["entry_numbers"]]
        check(calls == control["combined"]["syscall_order"], key + " syscall order")
        missing = [str(i) for i in g["entry_numbers"] if i not in data["handled_numbers"]]
        check(dict(collections.Counter(missing)) == g["unsupported_counts"], key + " guest counters")
        names = [data["syscall_names"][n] for n in missing]
        check(names == control["combined"]["injected_enosys"] and not control["baseline"]["injected_enosys"],
              key + " Linux faults")
        check(len(missing) == 14 and set(names) == set(REFUSED), key + " counts")
        check(calls[-1] == "exit_group" and len(calls) == (23 if key == "l1" else 22), key + " length")
        if output:
            check(calls[-2] == "write" and calls.count("write") == 1, key + " write order")
            streams[key + ".stdout"] = output.encode()
        else:
            check("write" not in calls, key + " unexpected write")
        print(f"{' '.join(argv)} | {len(calls)} syscall entries | {len(missing)} unsupported | exit {status}")
    check(sorted(streams) == data["published_streams"], "published names")
    tree = bytearray(b"OSIOS-MANIFEST-1")
    for filename, body in sorted(streams.items()):
        name = filename.encode("ascii")
        tree += struct.pack("<HHIQ32s", 1, len(name), 0, len(body), hashlib.sha256(body).digest()) + name
    digest = hashlib.sha256(tree).hexdigest()
    receipt = bytes.fromhex(guest["published_receipt_hex"])
    check(len(receipt) == 176 and struct.unpack_from("<QQ", receipt) == (6, 1), "publication identity")
    check(digest == receipt[104:136].hex() == MANIFEST, "publication digest")
    check(struct.unpack_from("<QQ", receipt, 136) == (sum(map(len, streams.values())), len(streams))
          == (17, 2), "published bytes and entries")
    print("Two files, 17 bytes. Manifest matches the recorded receipt:", digest)


def linux_control(path):
    tracer = shutil.which("strace")
    check(tracer, "Install strace on x86-64 Linux to use --linux")
    binary = path.read_bytes()
    check(hashlib.sha256(binary).hexdigest() == BINARY_SHA, "wrong BusyBox binary")
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "busybox"
        exe.write_bytes(binary)
        exe.chmod(0o700)
        for argv, output, status in CASES.values():
            for combined in (False, True):
                trace = Path(tmp) / "trace"
                cmd = [tracer, "-o", str(trace)]
                if combined:
                    cmd += ["-e", "inject=" + ",".join(REFUSED) + ":error=ENOSYS"]
                result = subprocess.run(cmd + [str(exe), *argv[1:]], env={}, cwd=tmp,
                                        capture_output=True, timeout=15)
                check((result.stdout, result.stderr, result.returncode) == (output.encode(), b"", status),
                      f"{argv}: unexpected Linux result {result!r}")
                names = [m.group(1) for line in trace.read_text().splitlines()
                         if "ENOSYS" in line and "INJECTED" in line
                         and (m := re.match(r"(\w+)\(", line))]
                print("Linux", argv[1], "combined" if combined else "baseline",
                      "| injected", len(names), "| exit", result.returncode, "| stdout", repr(result.stdout))
                if combined:
                    check(set(names) == set(REFUSED) and len(names) == 14,
                          "this Linux trace differs from the recorded fault pattern")
                else:
                    check(not names, "unexpected injection")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--linux", type=Path, metavar="BUSYBOX")
    args = parser.parse_args()
    review(json.loads(Path(__file__).with_name("record.json").read_text(encoding="utf-8")))
    if args.linux:
        linux_control(args.linux)
