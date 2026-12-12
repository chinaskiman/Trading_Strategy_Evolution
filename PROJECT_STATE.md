# Project state

**Updated:** 2026-12-12 (Asia/Tehran)

**Active task:** PHASE0-0002 — establish the project foundation

**Status:** Documentation foundation in progress on `bootstrap/project-foundation`; independent review required before merge.

**Current phase:** 0 — project foundation. No Rust application or experiments exist.

**Task issue:** https://github.com/chinaskiman/Trading_Strategy_Evolution/issues/1

## Verified observations

- The GitHub repository was empty before PHASE0-0002. Its default branch is `main`.
- Git 2.52.0, Rust/Cargo 1.96.0 with `x86_64-pc-windows-msvc`, Visual Studio 2019 x64 C++ tools, and Windows SDK 10.0.19041.0 were found locally. A build has not been run.
- The Project Director supplied `sr_confluence_engine.pine` locally. Its original 37,139 bytes are preserved at `baselines/sr_confluence_engine.pine`, SHA-256 `dece82a529acf667402d8935abfb80f2ad51364df64a8ff845892f7a70eb4069`. Its behaviour and performance have not been independently validated.

## Approved scope and handoff

- Initial instrument XAUUSD; 1H and 4H level detection; 15M entry observation; horizontal support and resistance; rejection as the first setup branch.
- Offline data import precedes live API integration. No live trading execution.
- This task creates documentation and the byte-preserved baseline only. Review the draft pull request; do not merge until independent review is complete.

## Blockers and unresolved decisions

- Rejection, acceptance, successful trade, stop-loss distance, reward-to-risk thresholds, indicator scoring, and historical success lack approved definitions.
- Initial dataset, source export format, date range, cost data, and test period are undecided.
- The local Git Credential Manager fails to load a required assembly; Git CLI push is unavailable in this environment. The authenticated GitHub connection can create remote commits and pull requests.

## Next handoff

Review PHASE0-0002 documentation and baseline preservation. Then specify the first XAUUSD data import and point-in-time validation task without defining strategy outcomes by implication.
