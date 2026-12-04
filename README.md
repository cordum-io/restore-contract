# Restore Contract

**Berlingot** is an experimental operating system for agent workloads. Its developers are proposing the **Restore Contract** so sandbox runtimes and the services they call can agree on what survives a restart. Implementers can review and use this draft independently of Berlingot.

A worker can return to a checkpoint after another service has already acted. What should the recovered worker be allowed to do next?

Suppose a publishing service accepted a report just before its reply was lost. The worker restarts with the report still on its to-do list. Its next decision depends on facts held outside the checkpoint: whether the report was published, which permissions the job still has, and how much of its budget remains.

![A worker checkpoint restores to a fresh attempt of the same job. The resource owner retains current grants, shared budget and operation outcomes outside the checkpoint.](images/restore-boundary.png)

**[Read the v0.1 discussion draft](docs/contract-v0.1.md)** for the five proposed requirements and the evidence a runtime or service adapter would report for each. Cross-runtime measurements are pending.

Implementers can use the [report template](docs/implementation-report.md) to share observations for a particular runtime, service and recovery mode.

## A question for implementers

When a downstream service records acceptance but the final outcome is unknown, what evidence would let your runtime resume dependent work? We welcome concrete examples that identify the service boundary, the information available there and what the worker may safely do next. [Join the maintainer discussion](https://github.com/cordum-io/restore-contract/discussions/3)

Published under [Apache-2.0](LICENSE).
