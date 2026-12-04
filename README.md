# Restore Contract

[![Latest Restore Contract documentation on Zenodo](https://zenodo.org/badge/DOI/10.5281/zenodo.24846869.svg)](https://doi.org/10.5281/zenodo.24846869)

![Berlingot. Keep the work. Try another path.](images/berlingot-share.png)

We’re building **Berlingot**, an experimental operating system for agents and the people who run them. We want you to be able to give a job a workspace, decide what it may touch and spend, and let it try several ways of solving a problem. If one attempt fails, the job should keep the work worth saving. When you come back, you should be able to see what each attempt did and choose which result to publish.

That’s the goal behind our Rust microkernel and the job services we’re building on top of it. We’ve qualified boot and kernel isolation on a single virtual CPU in QEMU. Our next milestone is a native job that can resume from a saved point in its work. [Read about Berlingot and what runs today](docs/berlingot.md).

[Preview the Restore Contract on GitHub (three-page PDF)](docs/berlingot-0.1.0-draft.4.pdf).

## Why we wrote the Restore Contract

A worker sends a report to a publishing service. The service accepts it, but the reply gets lost. When the worker restarts, “publish report” is still on its to-do list. Before it tries again, it needs to know whether the report went live, whether it still has permission to publish, and how much of the job’s budget remains. We’re sharing the draft so other runtimes and services can use the same rules.

![A worker checkpoint restores to a fresh attempt of the same job. The resource owner retains current grants, shared budget and operation outcomes outside the checkpoint.](images/restore-boundary.png)

**[Read the v0.1 discussion draft](docs/contract-v0.1.md)** for the five proposed requirements and the evidence a runtime or service adapter would report for each. Cross-runtime measurements are pending.

If you maintain a runtime, we’d like to hear what yours does. Use our [report template](docs/implementation-report.md) to describe one service and one recovery mode.

## A question for implementers

When a job restarts in your system, who can tell it whether a request actually took effect? We’d like to hear about one service, the record it keeps, and what the worker can do if that record is inconclusive. [Join the GitHub Discussion](https://github.com/cordum-io/restore-contract/discussions/3)

Published under [Apache-2.0](LICENSE).
