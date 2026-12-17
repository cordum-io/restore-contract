# Fourteen unsupported calls before the first write

**Berlingot development experiment · 16 December 2026**

Debian’s static amd64 BusyBox and a native program ran in one job under Berlingot. This was one successful x86-64 QEMU TCG boot with one vCPU and 1 GiB of memory. The first attempt on an earlier build failed during launch. A fix added the retained memory-region handles to the process startup record. This successful run used revision `49642a330370547e0996cd494a06260f539c1240`.

| Program | Nonempty output | Exit | Linux syscall entries | Unsupported |
| --- | --- | ---: | ---: | ---: |
| Native worker | `native\n` | 7 | — | — |
| `busybox echo berlingot` | `berlingot\n` | 0 | 23 | 14 |
| `busybox false` | None | 1 | 22 | 14 |

The Linux runtime has limited handling for six syscall numbers. For each invocation, 13 other syscall numbers appeared, including two calls to `clock_gettime`. The runtime counted unsupported calls and returned `-ENOSYS`. The two call sequences matched until `echo` issued `write` and `false` went straight to `exit_group`. The native controller published two nonempty files in one operation, 17 bytes in total. The program exit statuses above are distinct from the harness's final guest exit marker.

## Check the recorded data on any machine

Extract the files together and run the following with Python 3.10 or later.

```sh
python check.py
```

The reader compares the guest syscall entry order with a Linux reference run that forced the same 13 syscall numbers to return `ENOSYS`. It counts the guest entries independently of the saved unsupported-call counters. It also checks the exit statuses and hashes the expected nonempty files from the Linux control and the native fixture. The computed manifest must match bytes 104–135 of the recorded publication receipt.

`record.json` contains selected observation fields. We decoded the Linux call numbers from the saved contexts, the counts from each worker's final unsupported-call table and the statuses from the terminal records. The Linux fields come from the recorded baseline and combined fault traces. The published receipt is the original 176 bytes in hex. The hashes of the private source records identify the files used for extraction. Readers can check the published fields for internal consistency. They cannot reconstruct the full guest run from this extract.

## Repeat the Linux control

On x86-64 Linux use Python 3, `strace`, and the extracted binary from Debian trixie’s `busybox-static` package, version `1:1.37.0-6+b9`, architecture `amd64`. Use an ordinary unprivileged user. The environment must permit tracing your own child process. The original reference used Debian 13 and strace 6.13. A separate control with Ubuntu 22.04 under WSL and strace 5.16 also produced the expected outputs, statuses and 14 injected failures per command.

* The [Debian snapshot](https://snapshot.debian.org/archive/debian/20261213T022943Z/) path is `pool/main/b/busybox/busybox-static_1.37.0-6+b9_amd64.deb`.
* Package SHA-256 is `598a3fd92bdafc34cd81196b2952ad36e910e47a4ecf162f8ce5e8e262598e53`.
* Extracted executable SHA-256 is `7ae95c260622412ceba6eb9f45d68f616cdc091a1d71d6c0a08b5875bb2c31dd`.

From the directory containing the verified package and the script, run

```sh
dpkg-deb -x busybox-static_1.37.0-6+b9_amd64.deb extracted
python3 check.py --linux extracted/usr/bin/busybox
```

This option checks the executable digest before running anything from the package. It runs each command twice under Linux. The first run records ordinary behavior. The second injects the errors only into the traced BusyBox command. The output and exit status must stay the same. Different host setups may change the observed call sequence.

## Limits

The extract is from evidence commit `8d4363ce1bbc4b72193ff88a1a0c23a802e333b8`. It contains no OS image, kernel source, guest memory dump or Debian executable. The kernel is private. The successful guest boot was project-run. The local control only tests how these two invocations react to missing calls on Linux. Other BusyBox applets, shell pipelines, dynamic loading and general Linux compatibility remain outside this result.
