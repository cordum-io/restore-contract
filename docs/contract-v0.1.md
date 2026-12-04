# Restore Contract

Discussion draft v0.1 · 4 December 2026

We wrote this contract while designing recovery for **Berlingot**, our experimental operating system for agent workloads. Other runtimes and independently operated services can use it too.

We want a job to keep useful preparation while its workers explore different approaches. That gives us a boundary to design around. When a runtime restores a worker, its workspace may go back to an earlier point while the services it used have moved on. Here we describe what the runtime and a participating resource owner must agree on before the worker may act again. [How this fits into Berlingot](berlingot.md)

## Actors and scope

A **job** owns a grant and a budget. An **attempt** is one execution of that job. A **checkpoint** identifies recoverable state and a position in the job history. It may represent application state or an execution image. An **operation** identifies one unit of work at a participating resource owner. A **receipt** is the owner's durable record of its outcome.

Each implementation declares its recovery boundary, its failure assumptions and the services that participate. In particular, it identifies which storage preserves the authoritative grant, budget and operation history across every recovery it supports. This draft assumes that those records survive the declared failures and that the owner mediates the covered operation. A service offering neither authoritative outcome lookup nor duplicate suppression may leave an effect unresolved.

## Requirements proposed for review

| ID | Requirement | Observable evidence |
|---|---|---|
| R1 · Attempt identity | Restore and branch create a fresh attempt identity bound to the original job. History records the checkpoint and parent attempt. | The record links both attempts to one job and preserves their distinct identities. |
| R2 · Current authority | Before allowing a covered action, its owner applies the current grant, including expiry, revocation and single-use consumption. Old worker state cannot increase the effective scope. | Owner decisions identify the current grant version, refuse a revoked operation and permit an authorized control operation whose other preconditions hold. |
| R3 · Shared budget | All attempts account consuming resources against one job budget. Committed spending persists. Concurrent reservations and unsettled obligations count against admission under the published accounting policy. Releasable occupancy has its own accounting rules. | The authoritative ledger reconciles initial balance, commitments, reservations, releases and remaining capacity across attempts. |
| R4 · Operation identity | Trusted state binds an operation ID to the job, resource owner and logical request. The same logical work retains that identity across a retry. A conflicting request under the same ID receives an explicit conflict outcome. | The reconciliation history identifies which operation was retried and links it to the owner’s decision. |
| R5 · Effects and uncertainty | The owner suppresses another mutation for an already committed operation. Access to the stored receipt or its contents requires current authority. A worker receives reconciled outcomes before issuing new dependent effects. When the owner cannot establish completion, the runtime preserves the unknown outcome and holds dependent work until resolution. | An independent observer can distinguish committed, pending, unknown and refused work. The implementation documents atomicity or downstream idempotency assumptions at the final resource. |

## What an implementation publishes

Report the contract revision, implementation version, recovery mode, workload, participating owners, ledger placement and failure scope. For each requirement report **pass**, **fail**, **unsupported** or **unmeasured**, the observed outcome and an evidence reference. Claims apply to the named profile. Branching and logical restart are separate capabilities. When reporting latency, declare the start and stop events and include reconciliation time in any “ready to act” measurement.

A service confirms that a request was accepted but cannot say whether it committed. What evidence would allow another attempt to continue dependent work safely? The current proposal keeps that work on hold and lets unrelated work proceed where its authority and accounting are independently established.

## Related work and current status

ACRFence names Authority Resurrection and Action Replay and proposes a mitigation. The fak project published an application-specific check for repeated effects after restore. An individual Internet-Draft describes recovery of authority, resource-owner outcomes and budgets in cross-domain migration. We welcome examples of how you would check these guarantees across the runtimes and services you operate. [ACRFence](https://arxiv.org/abs/2603.20625) · [fak project note](https://github.com/anthony-chaudhary/fak/blob/6f99ca8c9fb5cf7bb529d08eb550ad6ac62e20c9/docs/notes/ACRFENCE-SOUND-RESTORE-2026-06-25.md) · [Task migration and recovery draft](https://datatracker.ietf.org/doc/draft-das-agent-task-migration-recovery/00/)

We’re publishing these requirements for review. We have yet to publish cross-runtime conformance results or an independent implementation report.
