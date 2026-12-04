# Why we’re building Berlingot

![Three striped berlingot sweets following a branching path.](../images/berlingot-launch.png)

An agent might spend most of a job getting ready: reading a collection of documents, building an index, opening tools and getting a workspace into shape. Then it reaches the interesting question. Should it try one approach or another? We’re building Berlingot so it can keep that preparation, try both approaches and bring the results back to the person who asked.

## One job from start to finish

Imagine asking an agent to check a collection of reports. You give it read access to the collection, a private place to write and a budget. We want it to build the index once and start two attempts from that point. One could look for inconsistencies by date, the other by author. Each would keep its own edits. Both would draw on the budget you gave the job. You could inspect the two results, choose one and publish it once.

We want the agent API, a command-line shell and eventually a graphical interface to show you that same job. If you revoke permission to publish while a worker is running, the service doing the publishing must honor your decision. If you close the shell, the job should keep going. Those are the behaviors we’re designing for.

## What runs today

We wrote a capability-based microkernel in Rust. A capability is a handle that lets a holder perform specific operations on a resource. We’ve qualified boot and kernel isolation on a pinned single-CPU QEMU configuration. In one test a worker faults and a peer keeps running. In another, a sender queues a message, then loses its permission before delivery. The receiver sees an empty queue. When delivery happens first, the receiver keeps the bytes it already received.

Why experiment with a kernel? A VM snapshot can bring back an index and the process that built it. It can’t tell that process whether a separate publishing service has already accepted its report. We want to test a design in which the kernel limits which service a worker can reach and the service checks the job’s current permissions and budget when it acts. A Linux runtime can implement the same contract with services outside its snapshot boundary.

In our design, a worker is a process and its workspace holds the files it can read or change. When it asks a service to publish a file, the service records the outcome under an operation ID. A fresh worker can use that ID to ask what happened. If the outcome is still unknown, work that depends on publication waits.

We’re building those job services first. Our next milestone is to interrupt a native archive job and resume it from saved application progress during the same boot. We want to see it honor a permission revoked in the meantime and account for work already done. After that, we can ask two workers to branch from the same running tool without giving either one a fresh budget.

## Where we’re taking it

Our first planned branching experiment uses a tool with a real cost to preparation, such as SQLite building an in-memory index. We want to measure time to useful work and memory use across branches, and compare those results with a tuned Linux setup running the same workload. Later milestones include durable workspaces, controlled network access, local CPU inference and access to hosted models. Training workloads, a graphical operator interface and GPU support are also part of the longer-term design.

We published the [Restore Contract](contract-v0.1.md) so other implementers can challenge these rules before we build warm branching around them. When a job restarts in your system, who can tell it whether a request actually took effect? [Join the GitHub Discussion](https://github.com/cordum-io/restore-contract/discussions/3).
