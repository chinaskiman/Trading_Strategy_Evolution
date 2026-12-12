# SCI-0001 — Chronological 6–4–2 allocation

- **Type:** Scientific decision
- **Status:** Approved allocation; operational boundaries and access protocol remain pending review
- **Date:** 2026-12-12 (Asia/Tehran)
- **Proposer:** DATA-0001 discussion on GitHub issue #3
- **Approver:** Project Director, [approval comment](https://github.com/chinaskiman/Trading_Strategy_Evolution/issues/3#issuecomment-7652858617)
- **Record author:** Codex
- **Related task:** [DATA-0001](https://github.com/chinaskiman/Trading_Strategy_Evolution/issues/3)

## Context

The project requires chronological validation and an untouched final out-of-sample (OOS) period. The Director approved the allocation below while keeping DATA-0001 Stage B on hold. The approval does not establish exact calendar boundaries, broker time mapping, warm-up length, purge or embargo horizons, or a retraining protocol.

## Approved decision

Use twelve chronological, non-overlapping logical samples with these roles:

| Samples | Role | Approved use |
| --- | --- | --- |
| S01–S06 | Development | Hypothesis development and method selection under the research protocol |
| S07–S10 | Walk-forward validation | Sequential evaluation under a frozen, predeclared protocol; protected from exploratory research and tuning |
| S11–S12 | Final OOS | Untouched final evaluation; access requires explicit Project Director authorization |

Do not use random allocation or select boundaries based on returns, labels, or strategy performance. Preserve original raw bytes. Do not physically partition the dataset under this decision. Structural integrity checks must be separated from outcome analysis. Earlier walk-forward blocks may enter later training only under a separately approved, predefined retraining protocol; once reused, they are no longer independent test data.

## Rationale and alternatives

The allocation implements the existing requirement for chronological validation and an untouched final test. Random splitting is excluded by the Director's decision. No comparison of other chronological allocations was approved or performed; this record makes no claim that 6–4–2 is statistically optimal.

## Decision limits and consequences

This approval is for the **allocation**, not for an actual split manifest, data access, Stage B implementation, or research-ready declaration. The [partitioning specification](../PARTITIONING_SPEC.md) states proposed controls and pending approvals. Exact boundaries and calendar mapping cannot be fixed until source timestamp provenance is verified. Warm-up, purge/embargo horizons, and retraining must be specified and reviewed before experiments use reserved blocks. The final OOS remains inaccessible without a further Director decision.

Stage B remains on hold pending broker metadata and native overlapping H1/H4 exports. No scientific outcomes were measured for this decision.
