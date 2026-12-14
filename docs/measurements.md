# After the publisher commits and the reply disappears

**Implementation report · 13 December 2026 · Berlingot project**

[Two-page summary (PDF)](berlingot-lost-reply-2026-12-14.pdf) · Comparison added 14 December 2026

[Restore Contract draft 4](https://github.com/cordum-io/restore-contract/blob/v0.1.0-draft.4/docs/contract-v0.1.md) · [Trial files and SHA-256](../evidence/) · [Offline analysis](../verify.py) · [Cite the dataset](https://doi.org/10.5281/zenodo.25184599)

In the first Linux trace, worker `a0` checkpointed job `archive-0001` with `project-report-v1` still pending. The publisher committed the report and charged four of six units. The harness withheld the reply and stopped the worker. A new worker, `a1`, retried the same operation. The publisher returned receipt `rcpt-6944aede9e134874a3f7afd0b20bf058`. Two units remained.

How would a new worker know when it could safely start a task that depended on that report? We measured the interval to the first evidence that the worker had permission to continue. We also asked what happened when a grant changed, when two children competed for the same balance and when the owner could give no answer.

## Lost-reply observations

| Series | Measured | p50 | p95 | Final observation in every measured trial |
| --- | ---: | ---: | ---: | --- |
| [Linux process](../evidence/linux.jsonl) | 100 | 40.244 ms | 44.771 ms | One report, four units charged |
| [Linux guest in a fresh Firecracker VMM](../evidence/firecracker.jsonl) | 100 | 42.166 ms | 49.487 ms | One report, four units charged |
| [Native controller, first run](../evidence/native-first.jsonl) | 128 | 0.948 ms | 1.136 ms | One published name and matching receipts |
| [Native controller, repeat](../evidence/native-repeat.jsonl) | 128 | 0.956 ms | 1.497 ms | One published name and matching receipts |

**These durations cannot rank the systems.** They measure different work and use different start and end events. All three environments ran on a Ryzen 9 9950X3D host. Percentiles use nearest rank within each series and exclude pilots and warm-ups. There were no recorded timeouts, duplicate publications or budget discrepancies in the measured Linux rows. All native rows passed the recorded checks.

### Linux application and VM · 5 December

The workers processed the same 11,264-byte archive into a 13-entry report. The host adapter retained grants, job identity and budget. Each trial used a fresh SQLite database. The owner stored the report, operation key, receipt and charge in one transaction. A separate observer reopened the database. Both clocks started at the host's restore request.

* **Process.** Ubuntu 22.04 on WSL2, affinity to two CPUs, 512 MiB process address-space limit. Each checkpoint was 2,036 bytes. Stop at permission delivery to the replacement.
* **VM.** Firecracker 1.18, Linux 6.12.118, one vCPU, 128 MiB of memory and 14,117 bytes of state. Each trial loaded a new full snapshot in a fresh VMM. Stop when the host observed the guest's authorized action. This is an upper bound on permission delivery.

In the first traced Linux row, subtract `restore_ns` (91,103,977,336,579) from `safe_ns` (91,104,016,645,731). The result is 39.309152 ms. The row is a pilot and contributes nothing to the reported median.

### Native controller · 11 December

An instrumented guest under QEMU/KVM used one vCPU and 1 GiB. The controller sealed an empty file and published its name with an undersized reply buffer. After the controller faulted, the replacement looked up the operation, repeated the publish and opened the input. No checkpoint or VM snapshot was loaded. Both controllers ran in the same boot.

Start at the job service's observation of the old controller's end. Stop after the replacement receives a successful `open_input` reply. Fault detection before the first timestamp falls outside the interval. Debugger stops bracketed the interval. Instrumentation overhead was not calibrated.

Both runs used four boots of 34 jobs each. The first two jobs per boot are warm-ups. A separate program used about one CPU during three boots of the first run. We stopped it and repeated the entire series. Desktop applications remained open. The repeat had a higher p95. We keep both sets of rows.

Check the first measured row of [the repeat](../evidence/native-repeat.jsonl), boot 1, job index 2. Its publication carries operation 65596. The lookup reply contains a 48-byte header followed by the 176-byte receipt. The repeated publication returns those same 176 bytes. The name record, destination revision and file ledgers stay unchanged. **Recovery itself costs four work units** for lookup (1), replay including name copy (2) and opening the input (1). This service work is distinct from the Linux publisher's four-unit report charge.

## Where recovery must stop

The Linux application campaign included 100 measured trials in each of nine scenarios. The table includes the controls and cases without a restore-to-permission time.

| Scenario in [linux.jsonl](../evidence/linux.jsonl) | Observation from the project harness | p50 / p95 in ms |
| --- | --- | ---: |
| `normal` | Uninterrupted execution spent four units | No restore |
| `precommit` | Request still pending at interruption, later charged once | 43.537 / 50.913 |
| `lost` | Committed report survived retry | 40.244 / 44.771 |
| `narrow` | Narrowed grant limited access to the outcome | No permission endpoint |
| `unknown` | Dependent work waited for resolution, including a deliberate 25 ms hold | 73.269 / 78.439 |
| `branch` | Two children each requested four of six units. Exactly one reservation was admitted before release. | Reservation test |
| `conflict` | A changed payload under the same operation key received a conflict | 42.977 / 48.731 |
| `expired` | Expired authority stayed expired | No permission endpoint |
| `consumed` | Previously used single-use authority stayed consumed | 43.142 / 48.018 |

Within the `unknown` series, from re-enabling resolution to permission the interval was 5.115 / 6.162 ms. The longer time above starts at restore. For conflict and consumed-right cases the endpoint refers to authorized dependent work. A rejected mutation does not become authorized because that endpoint exists.

## Where can a retry repeat work?

The answer depends on what survived the interruption. Two related projects check different points in that sequence.

| When the decision is made | What the system checks |
| --- | --- |
| Before saving memory | [AgentSessions](https://github.com/agent-primitives/sessions/pull/296) refuses a memory suspend or fork if the journal would let an unfinished turn run again and repeat a change already in memory. |
| After a template creation reply goes missing | [OpenSandbox 1.3.1](https://github.com/opensandbox-group/OpenSandbox/releases/tag/release-1.3.1) looks up the original Kubernetes object and checks its template ID. If the result is unclear, it keeps the entry pending and watches for confirmation. [Lost-reply tests](https://github.com/opensandbox-group/OpenSandbox/pull/3306) |
| When a replacement worker retries a publication | In our 100 Linux process restarts and 100 Firecracker restores, the publisher retained the operation ID, receipt and charge. An observer checked the database after each trial. Every trial ended with one report and one four-unit charge. |

The upstream descriptions come from the projects’ own tests. In our separate Linux process tests, a narrower grant limited access to the receipt, and dependent work waited while the outcome was unknown. In Berlingot, we checked the receipt bytes after restarting a controller within one boot.

## Coverage of the five requirements

Each cell describes **only the tested scope**. The project also ran functional tests beyond the timed native control. We name these separately because the raw timing rows cannot establish all five requirements.

| Rule | Linux process | Linux branch | VM snapshot | Native controller |
| --- | --- | --- | --- | --- |
| R1 · Identity | New process linked to parent checkpoint | Two fresh children | New VMM and linked attempt | Fresh controller linked to predecessor. No checkpoint in timed run. |
| R2 · Authority | Narrowing, expiry, single use | Unmeasured | Unmeasured | Narrowing and revocation tested separately. Expiry tested while running. Single-use unsupported in this build. |
| R3 · Budget | Charge survived restart | One held reservation, then release | Broader admission cases unmeasured | File ledgers stable on replay. Separate admission tests exercised racing requests. |
| R4 · Operation | Retry and changed payload | Unmeasured | Changed payload unmeasured | Identical retry measured. Separate conflict and cross-session cases. |
| R5 · Outcome | Committed, pending, unknown then resolved, refused | Unmeasured | Lost reply only | Lost reply measured. A test supervisor reported an unknown outcome after owner loss. The production supervisor was unqualified for this failure. Temporary unknown followed by resolution was unsupported. |

Separate native case identifiers at the tested base include `G3-RESTART`, `G3-T15`, `G3-T18`, `G3-EXPIRY`, `G3-T10`, `G3-T14`, `G3-T13`, `G3-T16`, `G3-LOST` and `G3-T07`. Those case reports are project observations. The public dataset contains the trial rows, without private test sources or the full per-case databases.

## Rechecking the report

Run `python verify.py` from the [repository root](../). The reader verifies checksums and exact trial membership, including the 10 Linux pilots, 30 Linux warm-ups and 16 native warm-ups. It recomputes nearest-rank percentiles from nanosecond timestamps. The Linux rows expose observer verdicts, charges, timings and discrepancy counts. The native rows also expose request and response bytes, lineage, name records and ledgers. The reader checks these fields directly. It cannot reconstruct absent owner databases or independently establish how a guest was built.

| Provenance | Identifier |
| --- | --- |
| Linux harness base, with instrumentation | `4bc4cdd8a8def1b917df2e31107be4aa55f4b323` |
| Native source base, with instrumentation | `2d76f6ef001e32040a9f66c3d138d4032933bc8a` |
| Earlier native evidence revision | `2c83c35d9b2ae151c4b9d39e0352cf283804c470` |
| Evidence revision containing repeat | `e68f443b8f61d49d5503f5eac74f9cd5e3672125` |
| Public contract revision | `e976c3fdfcc8a086b56fbc46c95fa643d6479618` |

The experiments assume a participating owner that survives worker loss. They establish no guarantee about host storage loss, machine reboot, bypass of the adapter or effects at another downstream service. Independent replication remains open. [Report one recovery mode in your system](implementation-report.md).
