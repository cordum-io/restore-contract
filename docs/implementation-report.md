# Implementation report

![A branching path above a continuous strip of ledger entries.](../images/restore-contract-cover.png)

We’d like to learn how your runtime handles recovery. Pick one configuration and one recovery mode. Give us enough detail to understand what you observed and where a second maintainer could check it. We’ve left every outcome unmeasured so you can fill in your own results. [Contract v0.1](contract-v0.1.md)

## Configuration

- Contract revision and implementation version or commit:
- Reporter and date:
- Recovery mode (logical restart, execution restore or branch):
- Workload and participating services:
- State restored from the checkpoint:
- Authoritative state retained by each resource owner:
- Failure assumptions and known exclusions:

## Observations

For each row, record **pass**, **fail**, **unsupported** or **unmeasured**. Fill the evidence column with a versioned link and the exact observation it supports. Record a reason for unsupported or unmeasured entries. One implementation can publish a separate report for each recovery mode it supports.

| Requirement | Outcome | Observation and evidence |
|---|---|---|
| R1 · Attempt identity | Unmeasured | |
| R2 · Current authority | Unmeasured | |
| R3 · Shared budget | Unmeasured | |
| R4 · Operation identity | Unmeasured | |
| R5 · Effects and uncertainty | Unmeasured | |

## Interpretation

Describe what another maintainer would need to repeat the observation. If a result depends on a particular downstream service or storage guarantee, identify it. If reporting latency, give the sample count, workload, start and end events, and indicate when dependent work was permitted to resume.

To share a report, link your published copy in a [repository issue](https://github.com/cordum-io/restore-contract/issues). Mention the implementation, recovery mode and contract revision in the title.
