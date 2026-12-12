# Research protocol — draft foundation

This document defines safeguards, not a trading strategy or a completed experiment.

## Research stages

1. **Candidate detection:** Record which level was produced, by which baseline or algorithm, with its source bars and earliest availability time.
2. **Structural description:** Compute characteristics from data available by that time. Keep these separate from future outcomes and from any indicator score.
3. **Subsequent behaviour:** Observe what happened after the level was available, under a predeclared event definition. No event or success definition is approved yet.
4. **Executable evaluation:** Only after setup and execution rules are approved, evaluate possible trades with available spread and other costs. Do not substitute market movement for executable profit.

## Experiment registration

Before running an experiment, record an ID, hypothesis, falsification criterion, stage, dataset ID and content hash, source code commit, configuration, evaluation period, random seed if applicable, test procedure, expected outputs, and known limitations. Record actual results and failures after execution. Keep raw observations distinct from interpretation.

## Validation and repeated testing

Partition data chronologically. Select models and rules using only development periods. Reserve a final test period, record each access, and do not repeatedly inspect it to tune decisions. Track all attempted hypotheses, configurations, and outcomes; assess multiple-testing risk before interpreting selected results. Specify any walk-forward procedure before use.

## Point-in-time rule

Every feature and candidate must carry an `available_at_utc` time. A decision at time `t` may use it only if `available_at_utc <= t`. A candle-derived value becomes available no earlier than the candle close and any documented source delay. Incomplete higher-timeframe bars cannot be treated as final. See `DATA_CONTRACT.md` for alignment rules.

## Pending approvals

Definitions of level encounter, rejection, acceptance, fakeout, breakout-pullback, trade success, stop, target, costs, and indicator score comparison require separate scientific specifications. This foundation supplies no values for them.
