# Project state

**Updated:** 2026-12-12 (Asia/Tehran)

**Active task:** DATA-0001 Stage A — offline structural validator implementation

**Status:** PR #7 was independently approved and Director-authorized for merge, then merged into `main` as `960de51930f4d8b68d8103e3f41e5a66416eb35e`. Draft PR #8 proposes an offline validator. REVIEW-DATA-0001-I requested a historical manifest compatibility check; metadata-only inspection found the expected `acquired` and chunk schema, and synthetic coverage is prepared for re-review. No validator run against market data is authorized. SCI-0001 records the Director-approved 6–4–2 allocation; `docs/PARTITIONING_SPEC.md` remains a proposal where decisions are unresolved. DATA-0001 Stage B remains on hold; no data was partitioned or analyzed for outcomes.

**Current phase:** DATA-0001 Stage A validator implementation for review. No Rust application or experiments exist.

**Task issue:** https://github.com/chinaskiman/Trading_Strategy_Evolution/issues/3

**Approved scientific allocation:** `docs/decisions/SCI-0001-chronological-allocation.md`; [Director approval](https://github.com/chinaskiman/Trading_Strategy_Evolution/issues/3#issuecomment-7652858617)

**Partitioning proposal:** `docs/PARTITIONING_SPEC.md`

**Acquisition tool:** `scripts/mt5_acquire.py`; latest sealed run ID `20261212T142354Z_209daa28`

**Offline validator:** `scripts/mt5_validate.py` in draft PR #8 (synthetic tests only; no real-data execution grant). Its offline grant and separate steward review files are attestations, not machine authentication of Director approval. The steward must independently verify the cited Director decision outside the CLI before any execution.

**Merged handoff PRs:** [#4](https://github.com/chinaskiman/Trading_Strategy_Evolution/pull/4) `50aef89c4724158d37584c5fd3378df101cc20a4`; [#5](https://github.com/chinaskiman/Trading_Strategy_Evolution/pull/5) `e97abc0ca6a19b05bcc917a74edc7769f9b6c5b5`; [#6](https://github.com/chinaskiman/Trading_Strategy_Evolution/pull/6) `aa4c0893b9939d0f6299d1f3b3a86845c9f32709`.

## Verified observations

- The GitHub repository was empty before PHASE0-0002. Its default branch is `main`.
- Git 2.52.0, Rust/Cargo 1.96.0 with `x86_64-pc-windows-msvc`, Visual Studio 2019 x64 C++ tools, and Windows SDK 10.0.19041.0 were found locally. A build has not been run.
- The Project Director supplied `sr_confluence_engine.pine` locally. Codex measured 37,139 bytes and SHA-256 `dece82a529acf667402d8935abfb80f2ad51364df64a8ff845892f7a70eb4069` before and after preserving it at `baselines/sr_confluence_engine.pine`. Its behaviour and performance have not been independently validated.
- Codex performed a preliminary structural scan of the supplied M15 CSV before block boundaries were assigned; the inspection and limitations are recorded on issue #3. The intact raw file now resides under ignored `data/raw/`; SHA-256 before and after the move was `342ddaff0ba976f46038c3ff7417f0419ecde4e101ff53e0f48205fcf08906e0`. No outcome analysis was performed.
- The authorized local Python acquisition used MetaTrader5 package 5.0.5735 and terminal build 6286. Two read-only runs returned identical native M15/H1/H4 file hashes and counts (59,491 / 14,893 / 3,926) within the stated request window, with no reported API errors. Raw rows and broker/terminal metadata remain in ignored local directories; no account-info call or trade operation was made.
- Those two sealed runs predate the structural checks added after REVIEW-DATA-0001-D. Their unchanged manifests report API status and hashes only; they are not retroactively structurally validated or research-ready. New acquisition runs will report validation failures and explicit unverified provenance flags.
- The Project Director reports the currently connected MT5 provider as MetaQuotes Ltd and the displayed server as MetaQuotes Ltd-Demo. This identifies the reported current UI connection only; historical feed provenance remains unverified. Official MT5 Python documentation and recent MQL5 forum observations disagree about timestamp interpretation. Native integer timestamps remain unmodified; their `time_utc` rendering is not accepted as verified UTC.
- The Project Director [confirms](https://github.com/chinaskiman/Trading_Strategy_Evolution/issues/3#issuecomment-7653602320) that the original `XAUUSD_M15_history.csv` was exported via Python from MetaQuotes Ltd-Demo, the same reported server as the newer native acquisition. This is Director-reported export provenance, not independent verification of the historical server/feed chain, original exporter/version, or bar-by-bar parity.
- A metadata-only read of the immutable latest acquisition manifest found SHA-256 `a72e5388c17439b7bd828b6268ccb47ff677b29eba862003ba503738f1731ddb`. It has run-level request bounds, three `acquired` timeframe records with 31 chunks each, declared row/file hashes and sizes, and per-chunk row counts and first/last timestamp fields. Its declared chunk accounting is internally consistent. This inspection did not read native CSV rows or certify the prior acquisition's structural validity or chunk provenance.

## Verification provenance

- **Codex local checks:** File presence, `git diff --check origin/main...HEAD`, clean working-tree status, SHA-256 comparison before/after the Pine move, and equality of the raw Pine file's Git blob and the stored blob. These are local checks, not CI results.
- **Remote reviews:** REVIEW-0002 inspected repository content and Git blob `46d0ff4db09745424f57906b45ee79b97cb71740` at `36683be6a6844611dd2d92af5ca325a6c8d62e22`. REVIEW-0003 approved the focused correction at `b3d0ac00ec8dee7482c38c5f27accadb55284a46` for Project Director merge. Neither review independently recomputed the raw-file SHA-256 or ran a Rust build or CI check.

## Approved scope and handoff

- Initial instrument XAUUSD; 1H and 4H level detection; 15M entry observation; horizontal support and resistance; rejection as the first setup branch.
- Offline data import precedes live API integration. No live trading execution.
- PHASE0-0002 documentation and the byte-preserved baseline are merged on `main`. Further application or scientific work needs a separate approved task.
- SCI-0001 approves only the 12-block allocation. Exact boundaries, access manifest, warm-up, purge/embargo, and retraining details remain unresolved. Final OOS integrity checks, model evaluation, and result disclosure each require separate Director authorization.
- The Project Director authorized Stage A Python history acquisition and the ordered merges of PRs #4, #5, and #6. Stage B Rust implementation, research use of acquired bars, and protected-sample analysis remain unauthorized.

## Blockers and unresolved decisions

- Rejection, acceptance, successful trade, stop-loss distance, reward-to-risk thresholds, indicator scoring, and historical success lack approved definitions.
- Native H1/H4 exports were acquired from the currently connected terminal. The Director reports the older M15 CSV came from the same server, but independent historical feed identity and bar-by-bar parity remain unverified. The server identifier was not exposed by the permitted terminal-info call; no account-info call was made. Historical timezone/DST and session rules, older CSV timestamp interpretation, spread semantics, partial-bar rules, possible historical feed revisions, and the approved research window remain unresolved. The acquisition queried only the older CSV's naive timestamp span plus a seven-day margin; it does not prove complete terminal or broker history. No exact partition boundaries are selected.
- The local Git Credential Manager fails to load a required `System.Memory` assembly, so Git CLI push is unavailable in this environment. For this documentation task, use the authenticated GitHub connection for remote commits; fetch the remote branch and verify its head and tree against local changes before further edits. Diagnose or repair Git Credential Manager in a separate approved maintenance task. Never place tokens in Git URLs, command arguments, project files, or logs.

## Next handoff

Obtain independent re-review of PR #8's focused hardening. A separate, scoped Director integrity grant and independently checked steward attestation are required before any real-data run, including potentially protected rows. A completed report requires a private completion marker; partial reports after interruption or power loss must be quarantined and reviewed by the steward. Do not compare market prices, normalize timestamps, aggregate timeframes, partition data, or implement Stage B. Obtain historical timezone/DST, session, timestamp, spread, completeness, and feed-provenance evidence from the provider. The two earlier sealed acquisition runs remain unvalidated and are not certified by implementation or synthetic tests.
