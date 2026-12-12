# DATA-0001 partitioning and access specification

**Status:** Stage A proposal. Only the 12-block 6–4–2 allocation in [SCI-0001](decisions/SCI-0001-chronological-allocation.md) is approved. No boundary, warm-up length, purge or embargo horizon, retraining policy, physical split, or Stage B implementation is approved here.

## Logical blocks and boundary gate

S01–S12 are ordered, non-overlapping **logical** blocks over a future validated XAUUSD dataset, not twelve files. Assign S01–S06 to development, S07–S10 to sequential walk-forward validation, and S11–S12 to final OOS. Once source timestamps are verified and normalized, propose exact UTC half-open intervals `[start_utc, end_utc)` with a documented boundary-selection method based only on time coverage and verified sessions. No return, label, price pattern, or strategy result may influence a boundary. Whether blocks should have approximately equal calendar duration remains an open choice; equal row counts are not assumed. Gaps and market closures are not filled or reclassified to make blocks look equal.

Before any research, approve and freeze a versioned split manifest. It must identify the raw and normalized dataset hashes, source/provenance and timezone mapping versions, session calendar version, exact boundary rule and UTC bounds for each block, role, access policy, warm-up/purge/embargo and retraining protocol versions, approver, freeze time, and manifest hash. Changes create a new manifest version and require review; they never silently replace the prior version. Keep raw data and restricted boundary details outside the public repository. The public handoff may record a manifest ID/hash and approval status without disclosing protected samples.

## Access controls and audit

| Material | Permitted before further approval | Restriction |
| --- | --- | --- |
| S01–S06 | Approved development work | Record experiments, code/data hashes, and all failed attempts. |
| S07–S10 | Controlled, sequential evaluation only after protocol freeze | No exploratory plots, hypothesis generation, threshold tuning, or repeated peeking. Open one block at its scheduled evaluation step. |
| S11–S12 | No access without explicit Project Director authorization, including for integrity processing | After authorization, a designated data steward may run integrity checks separately from any final evaluation. No market outcomes, prices, labels, charts, or model feedback may be disclosed without separate authorization. |

After the required access authorization, an integrity process may calculate hashes, schema/row counts, timestamp and OHLC validity counts, duplicate/gap counts, and rejection reasons across protected data **without exposing market outcomes**. Keep its detailed outputs local and access-controlled; publish only approved aggregate quality findings. Do not treat an integrity pass as permission for research or final evaluation. Record every protected-block access with actor, purpose, authorization, partition/manifest ID, timestamp, code and configuration hashes, artifacts produced, and whether results were disclosed. No access-control software is implemented yet; these are requirements for a later approved task.

### Separate final OOS permissions

S11–S12 require three distinct Director authorizations, granted only for named actors, operations, partitions, outputs, and time windows. One grant never implies another:

1. **Integrity processing:** A designated data steward may perform only bounded checks such as hashes and validation counts. The steward receives the minimum raw-data access needed, with no permission to train or select models. Reports to model-developing agents must omit prices, returns, labels, strategy outcomes, and diagnostics that reveal them.
2. **Final model evaluation:** A separate authorization may permit a frozen model and protocol to be evaluated on final OOS. An integrity grant does not permit this test. The evaluator must log the exact model, code, configuration, manifest, and outputs; results remain sealed until release is authorized.
3. **Result disclosure:** A separate authorization specifies which final OOS results may be released, to whom, and when. Permission to run the test does not permit disclosure or iterative feedback to model developers.

Record each grant and every access or disclosure in the protected access log, including authorizing Director decision, scope, actor, time, artifacts, and expiry or completion. Expired or out-of-scope grants require renewed authorization. These are policy requirements, not implemented access-control claims.

The preliminary whole-file structural scan of the supplied M15 CSV was disclosed in [DATA-0001](https://github.com/chinaskiman/Trading_Strategy_Evolution/issues/3#issuecomment-7652791149) before any exact blocks were assigned. It did not report strategy outcomes. Do not extend that scan into protected outcome analysis.

## Point-in-time and cross-boundary leakage prevention

- A decision at `t` may use a bar, feature, level, or model state only if its recorded `available_at_utc <= t`. A finalized higher-timeframe bar cannot enter its own interval; partial bars cannot masquerade as final.
- Fit scalers, imputers, models, thresholds, and candidate-selection rules only on the training data permitted for that fold. Freeze configuration before opening a walk-forward block. Never compute a global statistic using later blocks.
- A level or feature spanning a boundary may use **earlier available observations** as context, but no later observation or future confirmation may leak backward. The feature's availability includes all required inputs and confirmation delay.
- Keep training labels whose outcome windows cross an evaluation boundary out of that training fold. Record the label observation window and a purge rule before any labeled evaluation. If label horizons are not approved, labeled evaluation is blocked.
- Define any embargo from approved feature, outcome, and retraining carryover horizons before use; no arbitrary zero or numeric duration is assumed. An embargo cannot repair a feature that already uses future information.
- Verify broker timezone, DST, sessions, and native H1/H4 boundaries before assigning UTC blocks or aggregating bars. `time_utc` in the supplied CSV is not accepted as proof of UTC.

## Warm-up policy to specify before evaluation

For each block, derive the minimum historical context from the **approved** maximum feature lookback, higher-timeframe completion needs, and confirmation delays. Warm-up uses prior-time observations only to initialize state; its rows are not scored, included in evaluation metrics, or used to tune parameters. If a block begins without enough prior history, mark its initial portion unscorable or obtain separately approved earlier data. Record warm-up source intervals, availability, and excluded row counts in the manifest and experiment report. No duration is chosen yet. Access to final OOS for warm-up or evaluation remains gated by Director authorization.

## Walk-forward retraining policy gate

The default while no retraining protocol is approved is a **frozen method** selected on S01–S06; do not add S07–S10 to training or retune from their outcomes. Proposed optional policy for separate approval: at each boundary, train only on eligible earlier data under a fixed schedule, fixed algorithm/configuration and predeclared label/purge rules; then evaluate the next unopened block once. For example, S07 may join training for S08 only after S07 has been evaluated and only if the Director approves that rule in advance. If reused, S07 ceases to be independent test data for later work. Never use a later block to retrain for an earlier evaluation, and never count reused blocks as fresh independent evidence. Log each fold's training IDs, evaluation ID, model/configuration version, seed, data/manifest hashes, retraining event, and disclosed results.

### Repeated result exposure and method selection

Register **every** hypothesis and configuration exposed to S07–S10, including failed, partial, repeated, and negative runs. An exposure is any viewing or release of a block's performance, returns, labels, outcome-conditioned diagnostics, candidate rankings, or even a pass/fail signal that could guide a later choice. A rerun under a new code or configuration version does not make an already viewed block untouched again. Log the block, hypothesis and configuration IDs, code/data/manifest hashes, actor, time, reason, output recipients, fields disclosed, and whether the result influenced continuation or selection. Structural integrity counts that reveal no outcomes remain separately logged under the integrity policy.

**Default until separately approved: no selection or continuation decision based on walk-forward results.** Evaluate only the method frozen on S01–S06 under a predeclared protocol; keep performance outputs sealed from model-developing agents until an approved disclosure step. Before opening a block for any comparative or adaptive procedure, approve a candidate budget and a written selection/continuation rule, including allowed recipients, result fields, and disclosure timing. No numeric budget is assumed here. Repeated comparison or choosing a method after seeing walk-forward results turns those blocks into selection data; the selected performance must not be reported as independent confirmation. Preserve the full exposure history and label any later use accordingly. Final OOS cannot be used to repair this loss of independence without its own prior authorization.

## Current blockers and next gate

The broker/feed identity, exact symbol, export method, timestamp semantics and UTC/DST mapping, session calendar and H1/H4 boundaries, spread/volume semantics, partial-bar rules, native overlapping H1/H4 exports, and approved data window remain missing. Exact block boundaries, warm-up, purge/embargo horizons, and retraining policy therefore remain pending. DATA-0001 Stage B is on hold. Do not create physical partitions, application code, or protected-sample analyses under this specification.
