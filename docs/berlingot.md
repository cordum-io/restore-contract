# Berlingot OS

[Project](https://berlingot.io/) · [Architecture](https://berlingot.io/architecture/) · [Measurements](measurements.md) · [Image status](https://berlingot.io/releases/#system-image)

Berlingot is an experimental server operating system with a capability-based Rust kernel. Its unit of work is a job. The worker that happens to be running can disappear while the job still has an identity, an input, a budget and an outstanding request.

## How a replacement finds a publication

In [the recorded archive run](https://berlingot.io/recovery/), the worker faulted after a checkpoint. A fresh worker finished extracting the archive. The controller then sent a publish request under operation 4. The resource service committed it at event 9. The reply buffer was too small and the controller faulted before it got the outcome.

The job service gave the replacement controller the original operation range. The [run record](https://berlingot.io/recovery/run-record.json) shows its start at 1 and the publication offset at 3. The replacement could therefore ask about operation 4 after event 12. Retrying that request recovered its receipt. The output matched the expected 13-entry manifest and the job settled at event 15.

The kernel isolates processes and mediates access to their endpoints. The job service tracks attempts and grants. The resource service owns the publication and receipt. That division leaves the evidence outside a failed worker's address space. A Linux application can use an external owner too, as the [process restart experiment](measurements.md) illustrates. An arbitrary remote service would have to participate for this guarantee to extend to its effects.

## What has run

| Workload | Observation | Boundary |
| --- | --- | --- |
| [Native recovery](measurements.md) | Four boots in the repeated series, 128 measured controller restarts, one publication per trial | Empty-file control within a running guest. The archive replay above is a separate experiment. |
| [SQLite on WebAssembly](https://berlingot.io/sqlite/) | Ten report files and captured stdout matched all 194,121 reference bytes. A one-bit change to the expected manifest blocked publication. | In-memory database. After a trap a fresh attempt rebuilt the database. |
| [Operator session](https://berlingot.io/operator/) | A detached job continued and the operator could inspect the outcome. | Recorded serial session in QEMU. |
| [Archive jobs](https://berlingot.io/performance/) | The December 13 run completed a single archive in 1.950 ms versus 3.710 ms for a Linux process sandbox at the median. | One virtual CPU. In the four-vCPU batch test Linux delivered about 722 jobs/s and Berlingot about 323. |

## Can an unchanged Linux program publish a result?

On December 16, the [first recorded BusyBox experiment](../evidence/busybox/README.md) ran on development build `49642a330` in QEMU TCG with one virtual CPU and 1 GiB. The job ran Debian’s static x86-64 BusyBox twice alongside a native worker. The observer checked the exit statuses of all three programs. The one that produced no bytes, `busybox false`, exited 1 as expected.

A Linux `write` went to a captured stream. The native controller sealed the output and requested publication. The resource service issued one receipt for the two nonempty files. That boundary matters for recovery. An ordinary Linux program doesn’t have to speak the receipt protocol to produce output, and the supervisor still needs to arrange publication through a participating service.

The [record](../evidence/busybox/record.json) and [Python checker](../evidence/busybox/check.py) let a reader reconstruct the manifest and compare it with that receipt. The optional Linux control tests the two commands with selected system calls returning `ENOSYS`. This is one guest run on a development branch. Shell pipelines, dynamic binaries and recovery of a failed Linux worker remain outside this test.

## What remains open

Branching is experimental. The two-way budget race in the report used a Linux application checkpoint. The native tests do not establish recovery through a machine reset, loss of the resource owner's state or an uncooperative external API. There is no public boot image in this repository. The [local example](../lost_reply.py) and [record checker](../verify.py) run without access to the private OS source.

The [Restore Contract](contract-v0.1.md) can be implemented by other runtimes. It specifies the outcomes an observer needs to see and leaves the kernel, storage engine and checkpoint format to the implementer.
