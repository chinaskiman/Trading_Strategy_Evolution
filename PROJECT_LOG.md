# Project log

Chronological work history. Dates use the Project Director's Asia/Tehran timezone. Never record secrets or sensitive credentials.

## 2026-12-12 — PHASE0-0002 foundation started

- **Files changed:** `AGENTS.md`, `PROJECT_LOG.md` created as the first project files.
- **What and why:** Established the required Codex entry point and running work index before other repository changes.
- **Checks:** Local folder inspected; it was not a Git checkout. Git 2.52.0, Rust/Cargo 1.96.0, MSVC 14.29 x64 tools, and Windows SDK 10.0.19041.0 were found during BOOTSTRAP-0001. No build was run because no application exists.
- **Result:** Initial project notes are ready. The remaining foundation work is in progress.
- **Next:** Initialize Git, make the minimal initial commit, then add foundation documents and the byte-preserved Pine baseline on `bootstrap/project-foundation`.

## 2026-12-12 — PHASE0-0002 documentation and baseline prepared

- **Files changed:** Added `.gitattributes`, `.gitignore`, `README.md`, `PROJECT_STATE.md`, `docs/CONSTITUTION.md`, `docs/RESEARCH_PROTOCOL.md`, `docs/ARCHITECTURE.md`, `docs/DATA_CONTRACT.md`, `docs/COLLABORATION_PROTOCOL.md`, `docs/ROADMAP.md`, `docs/decisions/README.md`, `docs/tasks/TASK_TEMPLATE.md`, `docs/tasks/REPORT_TEMPLATE.md`, and `baselines/sr_confluence_engine.pine`; updated `PROJECT_LOG.md`.
- **What and why:** Established the approved documentation-first foundation, separate decision types, point-in-time and experiment reproducibility rules, collaboration handoff, and an unchanged indicator baseline. No scientific outcomes or strategy thresholds were invented.
- **Repository actions:** Initialized Git locally; created the initial guidance/log commit on `main` through the authenticated GitHub connection after Git CLI push failed; fetched `main`, created `bootstrap/project-foundation`, and opened task issue https://github.com/chinaskiman/Trading_Strategy_Evolution/issues/1. Remote `main` head before feature work: `1e864fcc8d6a81a88853f5d80c419fcdac6e8243`.
- **Checks:** Pine SHA-256 before and after the move: `dece82a529acf667402d8935abfb80f2ad51364df64a8ff845892f7a70eb4069`. The staged Git blob matched the raw file blob (`46d0ff4db09745424f57906b45ee79b97cb71740`), confirming byte preservation. Required files were present; Git diff whitespace check was rerun after fixing flagged Markdown line endings. No application tests apply because no application code was written.
- **Known issue:** Installed Git Credential Manager fails while loading `System.Memory`; Git CLI push is unavailable. The authenticated GitHub connection is available for remote writes.
- **Next:** Verify the foundation, commit and publish the feature branch, then open a draft PR for independent review. Do not merge before review.

## 2026-12-12 — REVIEW-0002 corrections prepared for independent re-review

- **Files changed:** `AGENTS.md`, `PROJECT_STATE.md`, `PROJECT_LOG.md`.
- **What and why:** Addressed all four required review corrections: current PR and review status; authorized creation of missing governance files and explicit reading of the collaboration protocol; a safe Git Credential Manager repair/workaround plan; and attribution of local checks versus ChatGPT's remote inspection. No application or scientific rules changed.
- **Review reference:** https://github.com/chinaskiman/Trading_Strategy_Evolution/pull/2#issuecomment-7652524541 reviewed commit `36683be6a6844611dd2d92af5ca325a6c8d62e22`. Draft PR #2 remains open and unmerged.
- **Commands and checks:** Before editing, Codex read the project notes and collaboration protocol, fetched `main` and `bootstrap/project-foundation`, confirmed local `HEAD` matched remote head, confirmed a clean working tree, and remeasured the Pine SHA-256. After editing, Codex checked the documentation diff and repeated the baseline and Git whitespace checks; actual results are recorded in the revised implementation report. ChatGPT's REVIEW-0002 inspected repository content and Git blob remotely but did not recompute the raw-file SHA-256, run a Rust build, or run CI.
- **Known issue:** Git CLI push remains blocked by Git Credential Manager's missing `System.Memory` assembly. Remote updates use the authenticated GitHub connection, followed by local fetch and tree verification. Tokens are not stored in files or passed as command arguments.
- **Next:** Submit the focused commit to `bootstrap/project-foundation`, update PR #2, and await independent re-review without merging.

## 2026-12-12 — PHASE0-0002 merged; post-merge handoff prepared

- **Files changed:** `PROJECT_STATE.md` and `PROJECT_LOG.md` on `docs/phase0-post-merge-state`; no Pine or application file changed.
- **What and why:** REVIEW-0003 approved corrected head `b3d0ac00ec8dee7482c38c5f27accadb55284a46`; the Project Director authorized merge of PR #2. GitHub merged it into `main` as `fb6a071c931bd1c3acf8e23e021550a10ac06f79`. This entry and the state update replace the stale pre-merge handoff.
- **Commands and checks:** Codex fetched `main`, verified the merge commit has the expected base and reviewed feature head as parents, and compared the merged Pine Git blob with the reviewed branch blob; both were `46d0ff4db09745424f57906b45ee79b97cb71740`. Documentation diff and working-tree checks were performed before publishing this handoff. No Rust build or CI check was run.
- **Known issue:** Git CLI push remains blocked by the local Git Credential Manager `System.Memory` failure. The authenticated GitHub connection is used for remote writes, followed by local fetch and tree comparison. No token is stored in project files or command arguments.
- **Next:** Review this post-merge state/log update. Create a separate task for an offline XAUUSD data import specification; keep strategy outcome rules and thresholds unresolved.

## 2026-12-12 — DATA-0001 Stage A chronological allocation recorded

- **Files changed:** Added `docs/decisions/SCI-0001-chronological-allocation.md` and `docs/PARTITIONING_SPEC.md`; updated `PROJECT_STATE.md` and appended this `PROJECT_LOG.md` entry. The intact raw `XAUUSD_M15_history.csv` was moved locally into ignored `data/raw/`; it was not staged or partitioned.
- **What and why:** Recorded the Director-approved chronological 6–4–2 allocation separately from proposed operational controls for access, leakage, warm-up, purge/embargo, and walk-forward retraining. Exact boundaries and horizons remain open. Stage B remains on hold.
- **Decision source:** https://github.com/chinaskiman/Trading_Strategy_Evolution/issues/3#issuecomment-7652858617. The earlier preliminary whole-file structural scan is disclosed on issue #3; no protected-sample outcome analysis was performed.
- **Checks:** Raw CSV SHA-256 before/after move: `342ddaff0ba976f46038c3ff7417f0419ecde4e101ff53e0f48205fcf08906e0`; `git check-ignore` confirmed `data/raw/` is ignored. Documentation diff/working-tree checks are reported in the associated review PR. No application build or tests were run.
- **Known issues:** Broker timestamp provenance and session mapping, native overlapping H1/H4 exports, and related metadata remain missing. Git CLI push remains blocked by Git Credential Manager; remote documentation commits use the authenticated GitHub connection with local fetch/tree verification.
- **Next:** Obtain and review missing metadata and exports; obtain independent review of the proposed partitioning controls. No data split, protected-sample analysis, Stage B code, or merge is authorized by this entry.

## 2026-12-12 — DATA-0001 Stage A review clarifications

- **Files changed:** `docs/PARTITIONING_SPEC.md` and this append-only `PROJECT_LOG.md` entry. SCI-0001 and the approved 6–4–2 allocation were left unchanged.
- **What and why:** Addressed [REVIEW-DATA-0001-B](https://github.com/chinaskiman/Trading_Strategy_Evolution/pull/5#issuecomment-7652975111): every walk-forward result exposure must be registered; default selection from S07–S10 is prohibited until a candidate budget and selection/continuation/disclosure policy is separately approved. Final OOS integrity checks, model evaluation, and result release require distinct Director authorizations and least-privilege access.
- **Checks and result:** Confirmed the branch matched remote PR #5 before editing. Documentation whitespace, changed-file, raw-data ignore, and baseline-hash checks are reported with the correction commit. No application build, CI, physical split, or protected-sample analysis was performed.
- **Known issues:** Broker metadata, native overlapping H1/H4 exports, boundary method, warm-up, purge/embargo, and retraining details remain unresolved. DATA-0001 Stage B remains on hold; PR #5 remains stacked on unmerged PR #4.
- **Next:** Commit the focused documentation correction, update PR #5, and request independent re-review without merging either PR.

## 2026-12-12 — DATA-0001 Stage A sealed MT5 acquisition

- **Files changed:** Added `scripts/mt5_acquire.py`; updated `PROJECT_STATE.md` and appended this log entry. Native CSVs and private metadata were saved only under ignored `data/raw/mt5_acquisition/` and `data/private/mt5_acquisition/`. The pre-existing `data/raw/XAUUSD_M15_history.csv` was not changed.
- **What and why:** The Director authorized a lightweight, read-only Python acquisition while Stage B remains on hold. The script attaches to the running terminal without credentials, reads terminal and symbol metadata through allowlisted fields, and exports native M15/H1/H4 API bars sequentially in monthly windows. It does not call account-info, trade, order, position, or Market Watch mutation functions. No outcome analysis or physical split was performed.
- **Commands and checks:** Python 3.14.3 and official MetaTrader5 package 5.0.5735 were found; one terminal64 process was running. The script passed Python syntax/help checks and ran twice. Independent local file recount and SHA-256 verification matched each run's manifest; both runs produced identical row counts, coverage, and file hashes. `git check-ignore` confirmed local data/tool output directories are excluded. No Rust build or CI run was performed.
- **Acquisition result:** The request envelope was `2024-02-04T23:00:00Z` to `2026-08-18T17:30:01Z` exclusive, derived from the older CSV's naive bounds with a seven-day margin solely for collection. Latest run `20261212T142354Z_209daa28`, terminal build 6286: M15 59,491 rows / 4,324,293 bytes / SHA-256 `04350ee73fc5d189469734e046fa49cd65244cc1ed7240294fed8d1e9a4b5c6c`; H1 14,893 / 1,088,347 / `cc780111bfe23622a2646d06decd1d31c3bbb637f33f6bf484e7e21b4fca8ba1`; H4 3,926 / 289,062 / `8e75f657e2041110e51417ac0af0c7c143de704c1824304b54a6c0a3c8f5dd6c`. Each timeframe used 31 bounded requests with zero API-error or empty chunks. Original CSV SHA-256 remained `342ddaff0ba976f46038c3ff7417f0419ecde4e101ff53e0f48205fcf08906e0`.
- **Known limits:** The API returned bars only within the requested envelope and terminal chart-history limits; full broker history is not established. Broker company and current symbol settings were captured privately, but broker server ID was unavailable without an account-info call. Current settings do not prove historical timezone/DST, session, spread, completeness, or feed-revision rules. The same-feed relationship to the older CSV remains unverified.
- **Next:** Report sanitized results on DATA-0001 issue #3, obtain missing provenance from the Director or broker, and independently review this Stage A script/handoff. Keep Stage B on hold and do not merge.

## 2026-12-12 — DATA-0001 Stage A acquisition review corrections

- **Files changed:** `scripts/mt5_acquire.py`, synthetic `tests/test_mt5_acquire.py`, `PROJECT_STATE.md`, and this append-only `PROJECT_LOG.md` entry. Existing raw exports and private manifests were not edited.
- **What and why:** Addressed [REVIEW-DATA-0001-D](https://github.com/chinaskiman/Trading_Strategy_Evolution/pull/6#issuecomment-7653286347). The exporter now checks each returned bar for half-open chunk and request membership, strict timestamp order and duplicates, finite positive OHLC consistency, and nonnegative integer tick volume, real volume, and spread. It retains every returned row in the sealed CSV without repair or deduplication, counts errors with bounded examples, and blocks success if any structural or API error occurs. The private manifest explicitly keeps broker-server identity, original CSV same-feed provenance, historical feed and session verification, and research readiness false with reasons.
- **Commands and checks:** `python -B -m unittest discover -s tests -p test_mt5_acquire.py -v` passed 8 synthetic mocked-MT5 tests. A local NumPy integer-index check passed. The previous acquisition files and manifests were checked by SHA-256 against their recorded values; no real acquisition was rerun. Git diff/ignore and working-tree checks are reported in the PR handoff. No Rust build or CI run was performed.
- **Result and limitation:** New code fails closed for invalid returned bars while preserving them for local forensic review. The two earlier sealed runs predate this validation and are not retroactively certified. Broker identity, original CSV provenance, historical timezone/DST and sessions, spread meaning, partial-bar rules, and Stage B approval remain unresolved.
- **Next:** Commit the focused corrections to draft PR #6, request independent re-review, and keep PR #6 stacked on #5 (which depends on #4). Do not merge or analyze protected outcomes.

## 2026-12-12 — Ordered merges of Stage A handoff pull requests

- **Files changed:** `PROJECT_STATE.md` and this append-only `PROJECT_LOG.md` entry on a separate post-merge handoff branch. The merged PRs changed only their previously reviewed files; no raw data, Pine baseline, or Stage B application code was changed by this handoff.
- **What and why:** The Project Director explicitly authorized merging PRs #4, #5, and #6 in sequence. Independent reviews approved their exact heads. Codex marked each draft ready, merged #4 into `main` as `50aef89c4724158d37584c5fd3378df101cc20a4`, retargeted #5 to `main` and merged it as `e97abc0ca6a19b05bcc917a74edc7769f9b6c5b5`, then retargeted #6 to `main` and merged it as `aa4c0893b9939d0f6299d1f3b3a86845c9f32709`. The state update removes stale draft-PR status while retaining Stage B's hold and the unresolved provenance decisions.
- **Checks and result:** GitHub reported each merge successful. Local `git fetch` confirmed the three merge commits on `origin/main` in order, each with the expected reviewed feature head as second parent. Before merging, the retargeted #5 diff contained only `PROJECT_LOG.md`, `PROJECT_STATE.md`, `docs/PARTITIONING_SPEC.md`, and `docs/decisions/SCI-0001-chronological-allocation.md`; #6 contained only `PROJECT_LOG.md`, `PROJECT_STATE.md`, `scripts/mt5_acquire.py`, and `tests/test_mt5_acquire.py`. `git diff --check` passed for both. Local `main` was fast-forwarded to the #6 merge. No new acquisition, Rust build, protected-sample analysis, or CI check was run.
- **Known issues:** The prior acquisition runs are not retroactively validated. Broker identity, original CSV same-feed provenance, historical timezone/DST and sessions, spread meaning, partial-bar rules, complete history, and research readiness remain unverified. Git CLI push remains blocked by local Git Credential Manager; remote handoff commits use the authenticated GitHub connection.
- **Next:** Independently review this post-merge state/log handoff. Keep DATA-0001 Stage B on hold and obtain missing broker and historical feed evidence before further scientific decisions or research use.

## 2026-12-12 — DATA-0001 Stage A provenance and reconciliation plan submitted

- **Files changed:** `PROJECT_STATE.md` and this append-only `PROJECT_LOG.md` entry on the post-merge handoff branch. The detailed plan was posted as [issue #3 comment 7653543279](https://github.com/chinaskiman/Trading_Strategy_Evolution/issues/3#issuecomment-7653543279). No raw file or private manifest was changed.
- **What and why:** The Director reported the current MT5 provider and displayed server as MetaQuotes Ltd and MetaQuotes Ltd-Demo. These are Director-reported current observations, not proof of the historical feed. The plan inventories existing acquisition metadata and hashes, proposes separately authorized whole-history offline structural validation and development-only M15/H1/H4 reconciliation, and sets a timestamp verification gate because official MT5 documentation and forum reports give competing interpretations. Native integer timestamps and the original CSV remain unchanged; `time_utc` is unverified.
- **Checks and result:** Read the new DATA-0001 issue instruction, existing private manifests as metadata, SCI-0001 and partitioning policy; verified PRs #4, #5 and #6 merged into `main`. Reviewed the cited MT5 documentation and forum pages. No raw market rows were processed, no additional validation was executed, no dependencies were installed, and no protected sample or strategy outcome was inspected. The plan is pending independent review and Director approval before execution.
- **Known issues:** Historical feed provenance, broker-backed timestamp/DST and session rules, original CSV export method, same-feed status, partial bars, spread semantics, completeness, final source selection, and Stage B authorization remain unresolved.
- **Next:** Obtain the Director and provider evidence listed on issue #3. Await independent review and scoped access authorizations before any data processing; keep Stage B on hold.

## 2026-12-12 — DATA-0001 Director-reported original M15 provenance

- **Files changed:** `PROJECT_STATE.md` and this append-only `PROJECT_LOG.md` entry on draft PR #7. No raw export, private manifest, script, test, or partitioning document changed.
- **What and why:** Addressed [REVIEW-DATA-0001-F](https://github.com/chinaskiman/Trading_Strategy_Evolution/pull/7#issuecomment-7653604762) using the [Director's clarification](https://github.com/chinaskiman/Trading_Strategy_Evolution/issues/3#issuecomment-7653602320): original `XAUUSD_M15_history.csv` was exported via Python from MetaQuotes Ltd-Demo, the same reported server as the newer native acquisition. Recorded this as Director-reported export provenance. Original exporter/version, historical server/feed chain, timestamp interpretation, historical sessions, possible feed revisions, and bar-by-bar parity remain unverified.
- **Checks and result:** Confirmed the review, Director comment, PR #7 head and clean local working tree before editing. The focused documentation diff and whitespace/changed-file checks are reported with the correction commit. No data validation, raw-row access, Stage B implementation, or merge was performed.
- **Next:** Commit the two-file clarification to PR #7 and request independent re-review. Continue Stage A planning only; keep Stage B on hold.

