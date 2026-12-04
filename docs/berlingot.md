# Why we’re building Berlingot

![Three striped berlingot sweets following a branching path.](../images/berlingot-launch.png)

An agent might spend most of a job getting ready: reading a collection of documents, building an index, opening tools and getting a workspace into shape. Then it reaches the interesting question. Should it try one approach or another? We’re building Berlingot so it can keep that preparation, try both approaches and bring the results back to the person who asked.

## One job from start to finish

Imagine asking an agent to check a collection of reports. You give it read access to the collection, a private place to write and a budget. We want it to build the index once and start two attempts from that point. One could look for inconsistencies by date, the other by author. Each would keep its own edits. Both would draw on the budget you gave the job. You could inspect the two results, choose one and publish it once.

We want the agent API, a command-line shell and eventually a graphical interface to show you that same job. If you revoke permission to publish while a worker is running, the service doing the publishing must honor your decision. If you close the shell, the job should keep going. Those are the behaviors we’re designing for.

## What runs today

We wrote a capability-based microkernel in Rust. A capability is a handle that lets a holder perform specific operations on a resource. We’ve qualified boot and kernel isolation on a pinned single-CPU QEMU configuration. In one test a worker faults and a peer keeps running. In another, a sender queues a message, then loses its permission before delivery. The receiver sees an empty queue. When delivery happens first, the receiver keeps the bytes it already received.

We’re now building the services that give a job an identity, a workspace and a record of its operations. The first recovery milestone is a native archive workload that starts a fresh worker from a logical checkpoint during the same boot. That checkpoint records the application's progress. Preserving a running tool’s memory and branching from it is a later milestone.

## Where we’re taking it

Our first planned branching experiment uses a tool with a real cost to preparation, such as SQLite building an in-memory index. We want to measure time to useful work and memory use across branches, and compare those results with a tuned Linux setup running the same workload. Later milestones include durable workspaces, controlled network access, local CPU inference and access to hosted models. Training workloads, a graphical operator interface and GPU support are also part of the longer-term design.

The Restore Contract grew out of one boundary we kept encountering: a worker can go back to an earlier point, but a service may have already spent money, delivered data or accepted a publication. We wrote down what the worker needs to learn before it acts again and how another implementer could check it. We’re sharing those requirements while the OS is in development. [Read the contract](contract-v0.1.md) or [tell us about a recovery decision in your system](https://github.com/cordum-io/restore-contract/discussions/3).
