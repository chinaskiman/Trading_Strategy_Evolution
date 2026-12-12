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

