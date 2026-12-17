# Restore Contract

A publisher commits a report. The caller dies before it sees the reply. Its replacement reads **publish report** from a checkpoint. Should it send the request again?

The [Restore Contract](docs/contract-v0.1.md) proposes five rules for this situation. A worker can return to an earlier point in its work. The service that owns the report still has to remember what happened, apply today's permissions and account for what the job already spent.

**[Read the draft](docs/contract-v0.1.md)** · [Specification PDF](docs/berlingot-0.1.0-draft.4.pdf) · [Results in two pages (PDF)](docs/berlingot-lost-reply-2026-12-14.pdf) · [Full measurement report](docs/measurements.md) · [Berlingot OS](docs/berlingot.md)

## Run the failure locally

From a checkout or the [14 December evidence archive](https://github.com/cordum-io/restore-contract/releases/tag/evidence-2026-12-14), use Python 3.10+ with its standard SQLite module. Extract the ZIP and run the following commands from its top-level folder. No external packages or network access are needed.

```sh
python lost_reply.py
```

```text
Blind retry: 2 published, 8 spent, receipt-1 -> receipt-2
With operation lookup: 1 published, 4 spent, receipt-1 -> receipt-1
Changed payload: conflict. After revocation: refused.
```

[The example](lost_reply.py) starts a worker, commits its request in a parent-owned SQLite database and closes the reply pipe. A new process submits the same intent. Both runs start with eight units so a depleted balance cannot hide a duplicate. Try changing the payload or the grant. The parent stays alive and keeps the database in memory.

## Check the measurements

[Berlingot](https://berlingot.io/) is the experimental server OS that prompted this draft. We also ran the recovery cases on Linux. The following observations come from **project-run experiments**. The small example above illustrates the failure independently of those measurements.

| Lost-reply experiment | Measured trials | Recorded outcome |
| --- | ---: | --- |
| [Linux process restart](evidence/linux.jsonl) | 100 | One report per trial. Spending stayed at four units. |
| [Linux guest restored in a fresh Firecracker VMM](evidence/firecracker.jsonl) | 100 | The same report and charge survived the restore. |
| [Berlingot controller restart](evidence/native-repeat.jsonl) | 128 | One published name per trial. Lookup and retry returned identical receipts. |
| [Earlier native run](evidence/native-first.jsonl) | 128 | Same outcome under different host load. Kept separate from the repeat. |

The native test published an empty file. Linux workers processed an archive. The clocks also stopped at different events. [Read the methods and limits](docs/measurements.md) or [compare the recovery checks in AgentSessions, OpenSandbox and our experiments](docs/measurements.md#where-can-a-retry-repeat-work).

```sh
python verify.py
python -B -m unittest
```

The [checker](verify.py) reads all 1,312 recorded rows including warm-ups and pilots, verifies the [digests](evidence/SHA256SUMS) and recomputes the timing tables. The [tests](test_verify.py) introduce errors to check that the reader detects them. These are offline checks. The [public OS image](https://berlingot.io/releases/#system-image) is still pending.

## How a Linux program’s output gets a receipt

On December 16, an unchanged static Debian BusyBox ran alongside a native program in one Berlingot development boot. Both BusyBox invocations encountered 14 unsupported calls. One printed `berlingot` and exited 0. The other, `false`, produced no output and exited 1. A native controller published the two nonempty streams from the job. The receipt covers 17 bytes.

[Inspect the experiment](evidence/busybox/README.md) or run the following from a current checkout with Python 3.10 or later.

```sh
python evidence/busybox/check.py
```

The [reader](evidence/busybox/check.py) compares the guest syscall order with the Linux control and checks the manifest against the [recorded receipt](evidence/busybox/record.json). On x86-64 Linux you can also repeat the control with the pinned Debian executable and `strace`. This experiment checks publication. It includes no restart and is separate from the December 14 recovery dataset.

## Implement the five requirements

![The job service connects successive attempts. The resource owner keeps current permissions, the shared budget and operation outcomes outside the worker checkpoint.](images/restore-boundary.png)

1. **Attempt identity.** Link each new attempt to the original job and its history.
2. **Current authority.** Check the grant again, including access to an old receipt.
3. **Shared budget.** Count spending and outstanding reservations across attempts.
4. **Operation identity.** Recognize a retry and detect a changed request under the same key.
5. **Effects and uncertainty.** Recover the outcome or hold work that depends on it.

Use the [implementation report template](docs/implementation-report.md) for one runtime, one service and one recovery mode. [Discuss an unresolved case](https://github.com/cordum-io/restore-contract/discussions/3) or [submit a report](https://github.com/cordum-io/restore-contract/issues).

Cite the [draft 4 specification](https://doi.org/10.5281/zenodo.24847423) for the proposed rules and the [14 December dataset](https://doi.org/10.5281/zenodo.25184599) for the trials, example and verifier. [Apache-2.0](LICENSE).
