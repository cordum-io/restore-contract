# Restore Contract

We’re building **Berlingot**, an experimental operating system for agent workloads. We wrote the **Restore Contract** to answer a question we face in Berlingot: when a worker restarts from a checkpoint, what can it safely do next?

A worker sends a report to a publishing service. The service accepts it, but the reply gets lost. When the worker restarts, “publish report” is still on its to-do list. Before it tries again, it needs to know whether the report went live, whether it still has permission to publish, and how much of the job’s budget remains. We’re sharing the draft so other runtimes and services can use the same rules.

![A worker checkpoint restores to a fresh attempt of the same job. The resource owner retains current grants, shared budget and operation outcomes outside the checkpoint.](images/restore-boundary.png)

**[Read the v0.1 discussion draft](docs/contract-v0.1.md)** for the five proposed requirements and the evidence a runtime or service adapter would report for each. Cross-runtime measurements are pending.

Implementers can use the [report template](docs/implementation-report.md) to share observations for a particular runtime, service and recovery mode.

## A question for implementers

When a downstream service records acceptance but the final outcome is unknown, what evidence would let your runtime resume dependent work? We welcome concrete examples that identify the service boundary, the information available there and what the worker may safely do next. [Join the maintainer discussion](https://github.com/cordum-io/restore-contract/discussions/3)

Published under [Apache-2.0](LICENSE).
