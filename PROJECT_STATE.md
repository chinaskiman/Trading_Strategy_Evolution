# Project state

**Updated:** 2026-12-12 (Asia/Tehran)

**Active task:** DATA-0001 Stage A — scientific allocation record and partitioning plan

**Status:** The Project Director approved chronological S01–S12 allocation (6 development, 4 walk-forward, 2 final OOS). DATA-0001 Stage B remains on hold. This decision record and partitioning specification are proposed on `docs/data-0001-partition-plan` for review; no data was partitioned.

**Current phase:** DATA-0001 Stage A planning. No Rust application or experiments exist.

**Task issue:** https://github.com/chinaskiman/Trading_Strategy_Evolution/issues/3

**Approved scientific allocation:** `docs/decisions/SCI-0001-chronological-allocation.md`; [Director approval](https://github.com/chinaskiman/Trading_Strategy_Evolution/issues/3#issuecomment-7652858617)

**Partitioning proposal:** `docs/PARTITIONING_SPEC.md`

**Foundation pull request (merged):** https://github.com/chinaskiman/Trading_Strategy_Evolution/pull/2

**Reviewed head:** `b3d0ac00ec8dee7482c38c5f27accadb55284a46`

**Merged `main` commit:** `fb6a071c931bd1c3acf8e23e021550a10ac06f79`

## Verified observations

- The GitHub repository was empty before PHASE0-0002. Its default branch is `main`.
- Git 2.52.0, Rust/Cargo 1.96.0 with `x86_64-pc-windows-msvc`, Visual Studio 2019 x64 C++ tools, and Windows SDK 10.0.19041.0 were found locally. A build has not been run.
- The Project Director supplied `sr_confluence_engine.pine` locally. Codex measured 37,139 bytes and SHA-256 `dece82a529acf667402d8935abfb80f2ad51364df64a8ff845892f7a70eb4069` before and after preserving it at `baselines/sr_confluence_engine.pine`. Its behaviour and performance have not been independently validated.
- Codex performed a preliminary structural scan of the supplied M15 CSV before block boundaries were assigned; the inspection and limitations are recorded on issue #3. The intact raw file now resides under ignored `data/raw/`; SHA-256 before and after the move was `342ddaff0ba976f46038c3ff7417f0419ecde4e101ff53e0f48205fcf08906e0`. No outcome analysis was performed.

## Verification provenance

- **Codex local checks:** File presence, `git diff --check origin/main...HEAD`, clean working-tree status, SHA-256 comparison before/after the Pine move, and equality of the raw Pine file's Git blob and the stored blob. These are local checks, not CI results.
- **Remote reviews:** REVIEW-0002 inspected repository content and Git blob `46d0ff4db09745424f57906b45ee79b97cb71740` at `36683be6a6844611dd2d92af5ca325a6c8d62e22`. REVIEW-0003 approved the focused correction at `b3d0ac00ec8dee7482c38c5f27accadb55284a46` for Project Director merge. Neither review independently recomputed the raw-file SHA-256 or ran a Rust build or CI check.

## Approved scope and handoff

- Initial instrument XAUUSD; 1H and 4H level detection; 15M entry observation; horizontal support and resistance; rejection as the first setup branch.
- Offline data import precedes live API integration. No live trading execution.
- PHASE0-0002 documentation and the byte-preserved baseline are merged on `main`. Further application or scientific work needs a separate approved task.
- SCI-0001 approves only the 12-block allocation. Exact boundaries, access manifest, warm-up, purge/embargo, and retraining details remain subject to review. Final OOS access requires explicit Director authorization.

## Blockers and unresolved decisions

- Rejection, acceptance, successful trade, stop-loss distance, reward-to-risk thresholds, indicator scoring, and historical success lack approved definitions.
- Broker/feed identity, exact symbol, export method, source timestamp meaning and UTC/DST mapping, sessions, native overlapping H1/H4 exports, cost-field semantics, partial-bar rules, and approved dataset window remain unresolved. No exact partition boundaries are selected.
- The local Git Credential Manager fails to load a required `System.Memory` assembly, so Git CLI push is unavailable in this environment. For this documentation task, use the authenticated GitHub connection for remote commits; fetch the remote branch and verify its head and tree against local changes before further edits. Diagnose or repair Git Credential Manager in a separate approved maintenance task. Never place tokens in Git URLs, command arguments, project files, or logs.

## Next handoff

Review SCI-0001 and the proposed partitioning controls. Keep Stage B on hold, request missing broker metadata and native H1/H4 exports, and do not open protected blocks or merge a documentation PR without review. The separate post-merge handoff in draft PR #4 is still unmerged.
