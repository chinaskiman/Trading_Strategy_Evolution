# Project state

**Updated:** 2026-12-12 (Asia/Tehran)

**Active task:** PHASE0-0002 — establish the project foundation

**Status:** Foundation documentation committed on `bootstrap/project-foundation`. Draft PR #2 is open and unmerged. REVIEW-0002 completed with changes requested; focused corrections are being submitted for independent re-review.

**Current phase:** 0 — project foundation. No Rust application or experiments exist.

**Task issue:** https://github.com/chinaskiman/Trading_Strategy_Evolution/issues/1

**Draft pull request:** https://github.com/chinaskiman/Trading_Strategy_Evolution/pull/2

**Reviewed commit:** `36683be6a6844611dd2d92af5ca325a6c8d62e22`

## Verified observations

- The GitHub repository was empty before PHASE0-0002. Its default branch is `main`.
- Git 2.52.0, Rust/Cargo 1.96.0 with `x86_64-pc-windows-msvc`, Visual Studio 2019 x64 C++ tools, and Windows SDK 10.0.19041.0 were found locally. A build has not been run.
- The Project Director supplied `sr_confluence_engine.pine` locally. Codex measured 37,139 bytes and SHA-256 `dece82a529acf667402d8935abfb80f2ad51364df64a8ff845892f7a70eb4069` before and after preserving it at `baselines/sr_confluence_engine.pine`. Its behaviour and performance have not been independently validated.

## Verification provenance

- **Codex local checks:** File presence, `git diff --check origin/main...HEAD`, clean working-tree status, SHA-256 comparison before/after the Pine move, and equality of the raw Pine file's Git blob and the stored blob. These are local checks, not CI results.
- **REVIEW-0002 remote inspection:** ChatGPT inspected repository content and Git blob `46d0ff4db09745424f57906b45ee79b97cb71740` at reviewed commit `36683be6a6844611dd2d92af5ca325a6c8d62e22`. ChatGPT did not independently recompute the raw-file SHA-256. No Rust build or CI check has been run.

## Approved scope and handoff

- Initial instrument XAUUSD; 1H and 4H level detection; 15M entry observation; horizontal support and resistance; rejection as the first setup branch.
- Offline data import precedes live API integration. No live trading execution.
- This task contains documentation and the byte-preserved baseline only. The draft PR requires independent re-review; do not merge before the Project Director's final decision.

## Blockers and unresolved decisions

- Rejection, acceptance, successful trade, stop-loss distance, reward-to-risk thresholds, indicator scoring, and historical success lack approved definitions.
- Initial dataset, source export format, date range, cost data, and test period are undecided.
- The local Git Credential Manager fails to load a required `System.Memory` assembly, so Git CLI push is unavailable in this environment. For this documentation task, use the authenticated GitHub connection for remote commits; fetch the remote branch and verify its head and tree against local changes before further edits. Diagnose or repair Git Credential Manager in a separate approved maintenance task. Never place tokens in Git URLs, command arguments, project files, or logs.

## Next handoff

Independently re-review the focused REVIEW-0002 corrections on draft PR #2. Keep the PR unmerged pending the Project Director's decision. After approval, specify the first XAUUSD offline data import and point-in-time validation task without implying strategy outcomes.
